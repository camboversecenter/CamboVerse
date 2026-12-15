import {describe,expect,it} from 'vitest';
import {vrArrival} from './vrArrival';

// The headset adds the visitor's own eye height to whatever floor this returns.
describe('where a VR visitor stands',()=>{
  it('puts their feet on the ground at an ordinary object or site',()=>{
    expect(vrArrival({})).toEqual([0,0,9]);
  });
  it('puts their feet on the ground at an aerial site',()=>{
    expect(vrArrival({aerial:true})).toEqual([0,0,16]);
  });
  it('keeps a hill viewpoint at its own height, less the eye height of its camera',()=>{
    const [x,y,z]=vrArrival({overviewOnly:true,overviewCamera:[3,21.6,-4]});
    expect([x,z]).toEqual([3,-4]);expect(y).toBeCloseTo(20);
  });
  it('starts a walk on its floor',()=>{
    expect(vrArrival({walkStart:[1,5.25,2]})).toEqual([1,4,2]);
    expect(vrArrival({terrainWalking:true})).toEqual([0,0,9.5]);
  });
});
