"""Summarise the model and ordered campaign route without a game install."""
import argparse
import json
import math
from pathlib import Path
import re
import statistics
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
import campus


def review(path):
    scene = campus.make(0)
    report = json.loads(path.read_text(encoding='utf-8'))
    left, bottom, right, top = campus.BOUNDS
    width, depth = right-left, top-bottom
    print(f'Campus rectangle: {width} x {depth} HU')
    print(f'At 39.37 HU per HUD metre: {width/39.37:.1f} x {depth/39.37:.1f} m')
    print(f'Playable buildings: {len(scene.buildings)}, upper decks: {len(scene.upper)}')

    def building(p):
        return next((k for k, x, y, w, d in scene.buildings
                     if abs(x-p[0])*2 < w and abs(y-p[1])*2 < d), None)

    inside = same = numbered = actions = 0
    legs, separation, events = [], [], []
    for i, chapter in enumerate(report['chapters'], 1):
        jobs = [g for a in scene.route if a['chapter'] == i for g in a['goals']]
        points = [j['pos'] for j in jobs]
        if points != [item['position'] for item in chapter['stops'][1:-2]]:
            raise ValueError(f"Stale route report for {chapter['map']}, rerun routecheck.py")
        sites = [building(p) for p in points]
        inside += sum(site is not None for site in sites)
        same += sum(a == b and a is not None for a, b in zip(sites, sites[1:]))
        numbered += sum(bool(re.search(r' 10[1-4] ', j['label'])) for j in jobs)
        separation.extend(math.dist(a[:2], b[:2]) for a, b in zip(points, points[1:]))
        legs.extend(chapter['legs'][:len(points)])
        events.extend(code for a in chapter['actions'] for code in a['passing_encounters'])
        actions += len(chapter['actions'])
        print(f"{chapter['map']}: {len(points)} targets, {chapter['distance_hu']:,.1f} HU")
    print(f'Inside footprints: {inside}, numbered rooms: {numbered}')
    print(f'Same-building adjacencies: {same}/{len(separation)}')
    distances = [leg['distance_hu'] for leg in legs]
    print(f'Min consecutive XY separation: {min(separation):.1f} HU')
    print(f'Combat legs under 1000 HU: {sum(d < 1000 for d in distances)}')
    print(f'Min/median/max combat leg: {min(distances):.1f} / '
          f'{statistics.median(distances):.1f} / {max(distances):.1f} HU')
    print(f'{actions} pairs, {len(events)} on-the-move events, no waits or kill thresholds')
    print(f"Unobstructed travel scenario at 220 HU/s: {report['distance_hu']/220/60:.1f} min")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('report', type=Path, nargs='?', default=ROOT/'dist/routecheck.json')
    review(parser.parse_args().report)
