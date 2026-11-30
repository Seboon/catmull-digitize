# -*- coding: utf-8 -*-
# ---------------------------------------------------------------------------
# Catmull-Digitize - QGIS plugin
# Curve engine: centripetal Catmull-Rom spline.
#
# Copyright (C) 2026 Sébastien Poudroux / Kheper 3D
# Contact: sebastien.poudroux@kheper3d.com
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
# ---------------------------------------------------------------------------
"""
Curve engine of CatmullDigitize.

The digitized shape is described by a list of `Node` (the clicked points, in map
coordinates). Each node is either *smooth* (the curve goes through it with a
continuous tangent) or a *cusp* (the curve breaks there). A node may also carry
a *trace*: the path found by the QGIS tracer from the previous node to it.

Between two breaks (cusp nodes, traced segments, ends of the line) the nodes are
joined by a centripetal Catmull-Rom spline. A run of only two nodes is therefore
a straight segment: clicking several cusp nodes in a row draws a polyline.

The whole geometry is recomputed from the node list, which keeps undo, live
parameter changes and smooth closing simple and reliable.
"""

from functools import lru_cache

import numpy as np


class Node:
    __slots__ = ("x", "y", "cusp", "trace")

    def __init__(self, x, y, cusp=False, trace=None):
        self.x = float(x)
        self.y = float(y)
        self.cusp = bool(cusp)
        # list of (x, y) from the previous node to this one (both included), or None
        self.trace = trace

    def xy(self):
        return (self.x, self.y)

    def __repr__(self):
        return "Node({:.3f}, {:.3f}{}{})".format(self.x, self.y, ", cusp" if self.cusp else "",
                                               ", trace" if self.trace else "")


def _linear(p1, p2, samples):
    t = np.linspace(0.0, 1.0, samples).reshape(samples, 1)
    return (1 - t) * p1 + t * p2


def catmullRomSpline(P0, P1, P2, P3, a, nodes):
    """
    Centripetal Catmull-Rom segment between P1 and P2.

    P0..P3 are (x, y) pairs, `a` the knot parametrization (0 uniform, 0.5 centripetal,
    1 chordal) and `nodes` the number of samples returned (both ends included).
    When two control points coincide the spline is undefined (division by zero): a
    straight segment P1-P2 is returned instead of NaN values.
    """
    P0, P1, P2, P3 = (np.asarray(p, dtype=float) for p in (P0, P1, P2, P3))
    nodes = max(2, int(nodes))

    def tj(ti, Pi, Pj):
        return float(np.hypot(*(Pj - Pi))) ** a + ti

    with np.errstate(divide="ignore", invalid="ignore"):
        t0 = 0.0
        t1 = tj(t0, P0, P1)
        t2 = tj(t1, P1, P2)
        t3 = tj(t2, P2, P3)
        t = np.linspace(t1, t2, nodes).reshape(nodes, 1)

        A1 = (t1 - t) / (t1 - t0) * P0 + (t - t0) / (t1 - t0) * P1
        A2 = (t2 - t) / (t2 - t1) * P1 + (t - t1) / (t2 - t1) * P2
        A3 = (t3 - t) / (t3 - t2) * P2 + (t - t2) / (t3 - t2) * P3
        B1 = (t2 - t) / (t2 - t0) * A1 + (t - t0) / (t2 - t0) * A2
        B2 = (t3 - t) / (t3 - t1) * A2 + (t - t1) / (t3 - t1) * A3
        C = (t2 - t) / (t2 - t1) * B1 + (t - t1) / (t2 - t1) * B2

    if not np.all(np.isfinite(C)):
        return _linear(P1, P2, nodes)
    # force exact end points (avoid tiny gaps between segments)
    C[0] = P1
    C[-1] = P2
    return C


def _phantom(P, first):
    """
    Extra control point before the first (or after the last) node of a run.

    Same rule as the original plugin: it is placed 1% of the extent of the
    nearby nodes away from the end node, opposite to its neighbour.
    """
    # as in the original plugin: the first 3 nodes for the start (so that the first segment does not
    # change any more once the third node is clicked), the last 4 for the end
    window = P[:3] if first else P[-4:]
    dom = window[:, 0].max() - window[:, 0].min()
    rng = window[:, 1].max() - window[:, 1].min()
    pct = 0.01
    if first:
        a, b = P[0], P[1]
    else:
        a, b = P[-1], P[-2]
    return np.array([a[0] + np.sign(a[0] - b[0]) * dom * pct,
                     a[1] + np.sign(a[1] - b[1]) * rng * pct])


MAX_VERTICES_PER_SEGMENT = 10000


def _resample(polyline, count):
    """`count` points regularly spaced along a polyline (both ends kept)."""
    lengths = np.hypot(*(polyline[1:] - polyline[:-1]).T)
    cumulative = np.concatenate([[0.0], np.cumsum(lengths)])
    total = cumulative[-1]
    if total <= 0 or count <= 2:
        return np.array([polyline[0], polyline[-1]])
    targets = np.linspace(0.0, total, count)
    x = np.interp(targets, cumulative, polyline[:, 0])
    y = np.interp(targets, cumulative, polyline[:, 1])
    result = np.column_stack([x, y])
    result[0] = polyline[0]
    result[-1] = polyline[-1]
    return result


def _curve_segment(P0, P1, P2, P3, tension, samples, max_spacing):
    """
    One curved segment. With `max_spacing` (> 0), the vertices are regularly spaced along the
    curve, at most `max_spacing` apart, instead of `samples` vertices per segment.
    A segment only depends on its 4 control points: results are cached, so that moving the
    mouse only recomputes the last segments of the drawing.
    """
    key = (float(P0[0]), float(P0[1]), float(P1[0]), float(P1[1]), float(P2[0]), float(P2[1]),
           float(P3[0]), float(P3[1]), float(tension), int(samples), float(max_spacing or 0))
    return _cached_segment(key).copy()


@lru_cache(maxsize=4096)
def _cached_segment(key):
    P0, P1, P2, P3 = (np.array(key[i:i + 2]) for i in (0, 2, 4, 6))
    tension, samples, max_spacing = key[8], key[9], key[10]
    if max_spacing <= 0:
        return catmullRomSpline(P0, P1, P2, P3, tension, samples)
    coarse = catmullRomSpline(P0, P1, P2, P3, tension, 64)
    length = float(np.sum(np.hypot(*(coarse[1:] - coarse[:-1]).T)))
    count = min(MAX_VERTICES_PER_SEGMENT, max(2, int(np.ceil(length / max_spacing)) + 1))
    dense = catmullRomSpline(P0, P1, P2, P3, tension, min(20000, max(64, 4 * count)))
    return _resample(dense, count)


def interpolate_run(points, tension, samples, closed=False, max_spacing=None):
    """
    Interpolate a run of points without breaks.
    Returns one array of points per segment: `samples` points, or regularly spaced points
    at most `max_spacing` apart when it is given.
    """
    P = np.asarray(points, dtype=float)
    n = len(P)
    if n < 2:
        return []
    if closed:
        if n < 3:
            return [np.array([P[i], P[(i + 1) % n]]) for i in range(n)]
        return [_curve_segment(P[i - 1], P[i], P[(i + 1) % n], P[(i + 2) % n], tension, samples, max_spacing)
                for i in range(n)]
    if n == 2:
        # straight segment: no need for intermediate vertices
        return [np.array([P[0], P[1]])]
    ext = np.vstack([_phantom(P, True), P, _phantom(P, False)])
    return [_curve_segment(ext[i], ext[i + 1], ext[i + 2], ext[i + 3], tension, samples, max_spacing)
            for i in range(n - 1)]


def _is_break(nodes, i):
    """A node breaks the spline if it is a cusp or touches a traced segment."""
    node = nodes[i]
    if node.cusp or node.trace:
        return True
    return i + 1 < len(nodes) and bool(nodes[i + 1].trace)


def segments(nodes, tension, samples, closed=False, max_spacing=None):
    """
    List of segments (arrays of (x, y)), one per pair of consecutive nodes
    (plus the closing one when `closed`).
    """
    n = len(nodes)
    if n < 2:
        return []

    if closed:
        breaks = [i for i in range(n) if nodes[i].cusp or nodes[i].trace
                  or (nodes[(i + 1) % n].trace)]
        if not breaks:
            return interpolate_run([nd.xy() for nd in nodes], tension, samples, closed=True,
                                   max_spacing=max_spacing)
        # rotate so the sequence starts (and ends) on a break, then treat it as open
        b = breaks[0]
        rotated = nodes[b:] + nodes[:b] + [nodes[b]]
        segs = segments(rotated, tension, samples, closed=False, max_spacing=max_spacing)
        # put the segments back in the original order (segment i starts at node i)
        k = (n - b) % n
        return segs[k:] + segs[:k]

    result = []
    i = 0
    while i < n - 1:
        if nodes[i + 1].trace:
            result.append(np.asarray(nodes[i + 1].trace, dtype=float))
            i += 1
            continue
        # collect a run starting at node i
        j = i + 1
        while j < n - 1 and not _is_break(nodes, j):
            j += 1
        run = [nd.xy() for nd in nodes[i:j + 1]]
        result.extend(interpolate_run(run, tension, samples, max_spacing=max_spacing))
        i = j
    return result


def join(segs):
    """Concatenate segments into a single list of (x, y), removing duplicated joints."""
    out = []
    for seg in segs:
        for p in seg:
            p = (float(p[0]), float(p[1]))
            if not out or out[-1] != p:
                out.append(p)
    return out


def sample_along(points, spacing, closed=False):
    """
    Points every `spacing` along a polyline, starting at its first vertex.
    The end of an open polyline is added too (unless it falls on the last regular point);
    for a closed one the end is the start and is not repeated.
    """
    P = np.asarray(points, dtype=float)
    if len(P) == 0:
        return []
    if len(P) == 1 or spacing <= 0:
        return [tuple(P[0])]
    lengths = np.hypot(*(P[1:] - P[:-1]).T)
    cumulative = np.concatenate([[0.0], np.cumsum(lengths)])
    total = cumulative[-1]
    if total <= 0:
        return [tuple(P[0])]
    distances = list(np.arange(0.0, total, spacing))
    tolerance = spacing * 1e-6
    if closed:
        if total - distances[-1] < tolerance:
            distances.pop()
    elif total - distances[-1] > tolerance:
        distances.append(total)
    result = []
    for d in distances:
        i = min(int(np.searchsorted(cumulative, d, side="right")) - 1, len(P) - 2)
        seg = lengths[i]
        t = 0.0 if seg == 0 else (d - cumulative[i]) / seg
        p = P[i] + (P[i + 1] - P[i]) * t
        result.append((float(p[0]), float(p[1])))
    return result
