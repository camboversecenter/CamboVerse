import { describe, it, expect } from 'vitest';
import { KHMER_LIFE, LIFE_GROUPS, UNGROUPED, groupEntries } from './khmerLife';

describe('Khmer Traditional Life groups', () => {
  it('places every entry in a group', () => {
    expect(UNGROUPED).toEqual([]);
  });

  it('names no entry that does not exist', () => {
    const ids = new Set(KHMER_LIFE.map(a => a.id));
    const unknown = LIFE_GROUPS.flatMap(g => g.ids).filter(id => !ids.has(id));
    expect(unknown).toEqual([]);
  });

  it('places every entry in exactly one group', () => {
    const seen = LIFE_GROUPS.flatMap(g => g.ids);
    const twice = seen.filter((id, i) => seen.indexOf(id) !== i);
    expect(twice).toEqual([]);
  });

  it('accounts for all of them', () => {
    expect(LIFE_GROUPS.reduce((n, g) => n + groupEntries(g).length, 0)).toBe(KHMER_LIFE.length);
  });
});
