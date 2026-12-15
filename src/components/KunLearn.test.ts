// @vitest-environment jsdom
import {act, createElement} from 'react';
import {createRoot, type Root} from 'react-dom/client';
import {afterEach, beforeEach, expect, it, vi} from 'vitest';
vi.mock('@react-three/fiber', () => ({Canvas: () => null, useFrame: () => {}, useThree: () => null}));
vi.mock('./ExploreControls', () => ({ExploreControls: () => null}));
import {createBody, KunLearn} from './KunLearn';
import {KUN_SETS, moveTimeline} from '../kunMoves';
import {solvePose} from '../kunBody';

let root: Root, host: HTMLElement;
const button = (text: string) => [...host.querySelectorAll('button')].find(b => b.textContent!.includes(text))!;
const click = (text: string) => act(async () => button(text).click());
beforeEach(async () => {
  vi.stubGlobal('IS_REACT_ACT_ENVIRONMENT', true);
  vi.stubGlobal('matchMedia', () => ({matches: false}));
  host = document.body.appendChild(document.createElement('div')); root = createRoot(host);
  await act(async () => root.render(createElement(KunLearn, {ultra: false, onQuality: () => {}})));
});
afterEach(async () => {await act(async () => root.unmount()); host.remove(); vi.unstubAllGlobals();});

it('offers all five sets and every move in the chosen one', async () => {
  for (const set of KUN_SETS) {
    await click(set.khmer);
    for (const move of set.moves) expect(button(move.khmer), move.id).toBeTruthy();
  }
});

it('opens on a moving technique and shows its name, meaning and book page', async () => {
  expect(host.querySelector('h2')!.textContent).toBe('កណ្ដាប់ដៃសរជ័យ');
  await click('មេគុនជើង');
  await click('ផ្ទាប់ចាន');
  expect(host.querySelector('h2')!.textContent).toBe('ផ្ទាប់ចាន');
  expect(host.textContent).toContain('Round kick with the shin to the neck or the head (temple)');
  expect(host.textContent).toContain('kick 7, book p.28');
});

it('steps on into the next set after the last move, and back again', async () => {
  for (let i = 0; i < 7; i++) await click('Next');
  expect(host.querySelector('h2')!.textContent).toBe('កែងរុញស្រប');
  await click('Previous');
  expect(host.querySelector('h2')!.textContent).toBe('ញាត់ខ្វែង');
});

it('pauses and plays, and says plainly that a teacher has not checked the poses', async () => {
  await click('Pause');
  expect(button('Play')).toBeTruthy();
  expect(host.textContent).toContain('No Kun Khmer teacher has reviewed');
});

it('puts the mannequin’s fists and head where the pose says', () => {
  const body = createBody('fighter', false), line = moveTimeline('punches', 'sar-chey'), pose = line.fighter(line.hits[0].time), joints = solvePose(pose);
  body.update(pose);
  for (const name of ['fistL', 'fistR', 'head'] as const) expect(body.group.getObjectByName(name)!.position.distanceTo(joints[name])).toBeLessThan(1e-6);
  body.dispose();
});
