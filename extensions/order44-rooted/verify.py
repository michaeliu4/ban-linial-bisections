#!/usr/bin/env python3
"""Verify the original 2046 rooted-colouring witnesses; Python 3.9+ stdlib."""
import argparse
from collections import deque
from functools import lru_cache
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
import tempfile
import urllib.request

HERE = Path(__file__).resolve().parent
GRAPH_FILE = 'snarks_44.04.oddness4.cyc4.g6'
GRAPH_SHA256 = 'd701f0cffce5aaba17315d2d9d3851bb747c4e1ece3e2cf188522237b388a0ef'
GRAPH_URL = 'https://houseofgraphs.org/data/snarks/oddness4/' + GRAPH_FILE
PAPER_URL = 'https://arxiv.org/html/1901.10911v1'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def decode(line):
    require(len(line) == 159 and ord(line[0]) - 63 == 44, 'Invalid order-44 graph6 record')
    require(all(63 <= ord(c) <= 126 for c in line), 'Invalid graph6 character')
    bits = ''.join(format(ord(c) - 63, '06b') for c in line[1:])
    edges = []
    k = 0
    for j in range(1, 44):
        for i in range(j):
            if bits[k] == '1':
                edges.append((i, j))
            k += 1
    require(set(bits[k:]) <= {'0'}, 'Nonzero graph6 padding')
    require(len(edges) == len(set(edges)) == 66, 'Expected 66 simple edges')
    return edges


def adjacency(edges, n=44):
    adj = [set() for _ in range(n)]
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    return adj


def structure(edges):
    adj = adjacency(edges)
    require(all(len(ns) == 3 for ns in adj), 'Input is not cubic')
    shortest = 45
    for a, b in edges:
        dist = {a: 0}
        queue = deque([a])
        while queue:
            v = queue.popleft()
            for w in adj[v]:
                if {v, w} == {a, b}:
                    continue
                if w not in dist:
                    dist[w] = dist[v] + 1
                    queue.append(w)
        require(len(dist) == 44, 'Input is disconnected or has a bridge')
        shortest = min(shortest, dist[b] + 1)
    require(shortest == 5, 'Input girth is not five')
    return adj


def verify_mask(edges, edge_index, mask):
    require(type(mask) is int and 0 <= mask < (1 << 45), 'Invalid positive mask')
    require(mask & (1 << 44) and bin(mask).count('1') == 23, 'Root or balance fails')
    a, b = edges[edge_index]
    physical = edges[:edge_index] + edges[edge_index + 1:] + [(a, 44), (b, 44)]
    adj = adjacency(physical, 45)
    require([len(ns) for ns in adj] == [3] * 44 + [2], 'Subdivision degree sequence fails')
    require(all(sum(((mask >> v) & 1) == ((mask >> w) & 1) for w in ns) <= 1
                for v, ns in enumerate(adj)), 'Monochromatic degree exceeds one')


def has_perfect_matching(edges, removed):
    adj = adjacency(edges[:removed] + edges[removed + 1:])
    neighbour_masks = [sum(1 << w for w in ns) for ns in adj]

    @lru_cache(None)
    def search(todo):
        if not todo:
            return True
        vertices = [v for v in range(44) if todo & (1 << v)]
        v = min(vertices, key=lambda w: bin(neighbour_masks[w] & todo).count('1'))
        return any(search(todo & ~(1 << v) & ~(1 << w))
                   for w in adj[v] if todo & (1 << w))

    return search((1 << 44) - 1)


def parse_paper(raw):
    class Text(HTMLParser):
        def __init__(self):
            super().__init__()
            self.parts = []
        def handle_data(self, value):
            self.parts.append(value)
    parser = Text()
    parser.feed(raw.decode())
    text = ' '.join(parser.parts)
    text = text[text.index('Appendix 2:'):]
    blocks = re.findall(r'\{\s*0:\s*[0-9\s;:]+\}', text)
    require(len(blocks) == 31, 'Expected 31 published adjacency blocks')
    result = []
    for block in blocks:
        adj = {int(v): list(map(int, ns.split()))
               for v, ns in re.findall(r'(\d+):\s*([\d\s]+)(?:;|\})', block)}
        require(set(adj) == set(range(44)), 'Published vertex labels mismatch')
        result.append([adj[v] for v in range(44)])
    return result


def check_integrity():
    manifest = json.loads((HERE / 'MANIFEST.json').read_text())
    for row in manifest['files']:
        path = (HERE / row['path']).resolve()
        require(HERE in path.parents and path.is_file(), 'Missing or nonlocal extension input')
        raw = path.read_bytes()
        require(len(raw) == row['bytes'] and digest(raw) == row['sha256'], 'Integrity mismatch: ' + row['path'])


def self_test(edges, mask):
    verify_mask(edges, 0, mask)
    for corrupt in (mask ^ (1 << 44), mask | (1 << 45), 0):
        try:
            verify_mask(edges, 0, corrupt)
        except ValueError:
            continue
        raise ValueError('Corrupt witness accepted')
    # Balanced and root-positive, but one vertex has three positive neighbours.
    adj = adjacency(edges[1:] + [(edges[0][0], 44), (edges[0][1], 44)], 45)
    positives = {44, 0} | adj[0]
    for v in range(45):
        if len(positives) == 23:
            break
        positives.add(v)
    try:
        verify_mask(edges, 0, sum(1 << v for v in positives))
    except ValueError:
        return
    raise ValueError('Balanced excessive monochromatic degree accepted')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-sources', action='store_true', help='Also fetch graph6 and primary Appendix 2')
    parser.add_argument('--regenerate', action='store_true', help='Compile original C++17 solver and compare all original masks')
    args = parser.parse_args()
    check_integrity()
    raw = (HERE / GRAPH_FILE).read_bytes()
    require(len(raw) == 4960 and digest(raw) == GRAPH_SHA256, 'Original graph input mismatch')
    graphs = raw.decode('ascii').splitlines()
    require(len(graphs) == len(set(graphs)) == 31, 'Expected 31 distinct graph records')
    paper = json.loads((HERE / 'paper-adjacency.json').read_text())['graphs']
    require(len(paper) == 31, 'Incomplete primary adjacency data')
    if args.check_sources:
        require(urllib.request.urlopen(GRAPH_URL, timeout=45).read() == raw, 'Live graph data mismatch')
        live = parse_paper(urllib.request.urlopen(PAPER_URL, timeout=45).read())
        require(live == paper, 'Live primary adjacency lists mismatch')
    data = json.loads((HERE / 'witnesses.json').read_text())
    records = data['graphs']
    require(len(records) == 31, 'Incomplete witness records')
    expected_lines = []
    for i, (line, record, published) in enumerate(zip(graphs, records, paper)):
        require(record['file_record'] == i + 1 and record['graph6_sha256'] == digest(line.encode()), 'Witness graph identity/order mismatch')
        edges = decode(line)
        adj = structure(edges)
        require([sorted(ns) for ns in adj] == [sorted(ns) for ns in published], 'Primary labelled graph mismatch')
        masks = record['positive_masks_by_edge']
        require(len(masks) == 66, 'Incomplete edge coverage')
        for edge_index, mask in enumerate(masks):
            verify_mask(edges, edge_index, mask)
            require(has_perfect_matching(edges, edge_index), 'H minus root lacks a perfect matching')
            expected_lines.append(f'W {line} {edge_index} 44 {mask}')
        if i == 0:
            self_test(edges, masks[0])
    stream = ('\n'.join(expected_lines) + '\n').encode()
    require(digest(stream) == data['witness_stream_sha256'], 'Original solved witness stream mismatch')
    if args.regenerate:
        with tempfile.TemporaryDirectory() as tmp:
            exe = str(Path(tmp) / 'rooted-check')
            subprocess.run(['c++', '-O3', '-std=c++17', str(HERE / 'rooted_check.cpp'), '-o', exe], check=True)
            result = subprocess.run([exe, '--cubic', '--witness'], input=raw, capture_output=True, check=True)
        lines = result.stdout.decode().splitlines()
        require(not result.stderr and lines[:-1] == expected_lines, 'Regenerated original witnesses differ')
        stats = json.loads(lines[-1])
        require(stats['rooted_instances'] == stats['matching_hypothesis'] == stats['satisfied'] == 2046 and stats['failed'] == 0, 'Solver aggregate mismatch')
    print(json.dumps({'passed': True, 'graphs': 31, 'edges_per_graph': 66,
                      'original_witnesses_verified': len(expected_lines), 'perfect_matchings_checked': 2046,
                      'primary_labelled_graph_matches': 31, 'negative_controls_passed': 4,
                      'live_sources_checked': args.check_sources, 'original_solver_regenerated': args.regenerate}, indent=2))


if __name__ == '__main__':
    main()
