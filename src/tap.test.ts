import {describe,expect,it} from 'vitest';
import {isTap} from './tap';

/** What the XR pointer library hands to R3F click handlers: reading `delta` throws. */
const headsetEvent={get delta():number{throw new Error('not supported');}};

describe('telling a tap from a drag',()=>{
  it('accepts a still pointer and rejects a drag on a flat screen',()=>{
    expect(isTap({delta:2},5)).toBe(true);
    expect(isTap({delta:9},5)).toBe(false);
  });
  it('treats a headset trigger click as a tap instead of throwing',()=>{
    expect(isTap(headsetEvent,5)).toBe(true);
  });
});
