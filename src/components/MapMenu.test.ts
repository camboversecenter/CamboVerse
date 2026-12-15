// @vitest-environment jsdom
import {act, createElement} from 'react';
import {createRoot, type Root} from 'react-dom/client';
import {afterEach, beforeEach, expect, it, vi} from 'vitest';
import {MapMenu, MAP_MENU, type MapPage} from './MapMenu';

const PAGES: MapPage[] = ['tools', 'village', 'farm', 'grove', 'robam', 'fashion', 'songs', 'ceremonies', 'games', 'kunKhmer', 'sakYant', 'meditation', 'alphabet', 'lab', 'place', 'passport'];
let root: Root, host: HTMLElement;
const onOpen = vi.fn();
const button = (text: string) => [...host.querySelectorAll('button')].find(b => b.textContent!.includes(text));
const click = (text: string) => act(async () => button(text)!.click());
const openGroups = () => [...host.querySelectorAll('[aria-expanded=true]')].map(b => b.textContent);

beforeEach(async () => {
  vi.stubGlobal('IS_REACT_ACT_ENVIRONMENT', true);
  onOpen.mockClear();
  host = document.body.appendChild(document.createElement('div'));
  root = createRoot(host);
  await act(async () => root.render(createElement(MapMenu, {open: false, onOpen})));
});
afterEach(async () => {await act(async () => root.unmount()); host.remove(); vi.unstubAllGlobals();});

it('shows six choices, not sixteen', () => {
  expect([...host.querySelectorAll('button')].map(b => b.getAttribute('aria-label') ?? b.querySelector('span:not([aria-hidden])')!.textContent))
    .toEqual(['Khmer Life', 'Arts & Dress', 'Traditions & Ceremonies', 'Learn', 'Place', 'Passport']);
});

it('still reaches every page, with Kun Khmer in two groups', async () => {
  for (const entry of MAP_MENU) {
    if (!entry.items) {await click(entry.icon + entry.label); continue;}
    for (const item of entry.items) {
      await click(entry.icon + entry.label);
      await click(item.icon + item.label);
    }
  }
  expect(onOpen.mock.calls.map(([page]) => page).sort()).toEqual([...PAGES, 'kunKhmer'].sort());
});

it('keeps the games with the traditions, and the four Khmer Life pages together', () => {
  const inside = (label: string) => MAP_MENU.find(e => e.label === label)!.items!.map(i => i.page);
  expect(inside('Khmer Life')).toEqual(['tools', 'village', 'farm', 'grove']);
  expect(inside('Arts & Dress')).toEqual(['robam', 'kunKhmer', 'fashion', 'songs']);
  expect(inside('Traditions & Ceremonies')).toEqual(['ceremonies', 'games', 'kunKhmer', 'sakYant', 'meditation']);
});

it('opens one group at a time and closes by tapping again, outside, or Escape', async () => {
  await click('Khmer Life');
  expect(button('Virtual Farm')).toBeTruthy();
  await click('Learn');
  expect(openGroups()).toHaveLength(1);
  expect(button('Virtual Farm')).toBeFalsy();
  await click('Learn');
  expect(openGroups()).toHaveLength(0);

  await click('Learn');
  await act(async () => {document.body.dispatchEvent(new Event('pointerdown', {bubbles: true}));});
  expect(openGroups()).toHaveLength(0);

  await click('Learn');
  button('Khmer Alphabet')!.focus();
  await act(async () => {document.activeElement!.dispatchEvent(new KeyboardEvent('keydown', {key: 'Escape', bubbles: true}));});
  expect(openGroups()).toHaveLength(0);
  expect(document.activeElement).toBe(button('Learn'));
});
