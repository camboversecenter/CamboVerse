import {describe,expect,it} from 'vitest';
import {Box3,Vector3} from 'three';
import {LIFE_VR,vrNeighbour,vrPlacement,vrPanelText,vrSidePanelPose} from './lifeVR';
import {KHMER_LIFE} from './khmerLife';

const plough=KHMER_LIFE.find(a=>a.id==='neangkoal')!;
// 3 m long, 1 m tall, 0.8 m deep, off-centre and sunk below its own origin.
const box=new Box3(new Vector3(-1,-.2,-.3),new Vector3(2,.8,.5));
const placed=(size:'real'|'bigger')=>{
  const {scale,position}=vrPlacement(box,size,0);
  const at=(v:Vector3)=>v.clone().multiplyScalar(scale).add(new Vector3(...position));
  return {scale,min:at(box.min),max:at(box.max)};
};

describe('an object standing in VR',()=>{
  it('is life size: one metre of model is one metre of room',()=>{
    const p=placed('real');
    expect(p.scale).toBe(1);expect(p.max.x-p.min.x).toBeCloseTo(3);
  });
  it('rests on the ground, centred, whatever its own origin is',()=>{
    for(const size of ['real','bigger'] as const){
      const p=placed(size);
      expect(p.min.y).toBeGreaterThanOrEqual(0);expect(p.min.y).toBeLessThan(.04);
      expect(p.min.x+p.max.x).toBeCloseTo(0);
    }
  });
  it('grows away from the visitor, so it never swallows them',()=>{
    expect(placed('real').max.z).toBeCloseTo(0);
    const big=placed('bigger');
    expect(big.max.z).toBeCloseTo(0);expect(big.scale).toBe(2);
  });
});

describe('moving between objects in VR',()=>{
  it('goes round every VR object and comes back',()=>{
    const ids=Object.keys(LIFE_VR);
    let id=ids[0];const seen=[id];
    for(let i=1;i<ids.length;i++){id=vrNeighbour(id,1);seen.push(id);}
    expect(new Set(seen).size).toBe(ids.length);
    expect(vrNeighbour(id,1)).toBe(ids[0]);expect(vrNeighbour(ids[0],-1)).toBe(id);
  });
  it('only names objects that are on the page, with parts to explore',()=>{
    for(const id of Object.keys(LIFE_VR))expect(KHMER_LIFE.find(a=>a.id===id)?.parts.length,id).toBeGreaterThan(0);
  });
});

describe('what the VR panel says',()=>{
  it('introduces the object with its Khmer name, story and an honest draft note',()=>{
    const t=vrPanelText(plough,null);
    expect(t.title).toContain(plough.khmer);expect(t.title).toContain('Neangkoal');
    expect(t.body).toContain(plough.story);expect(t.body).toContain(plough.utilities[0]);
    expect(t.footer).toContain('draft');
  });
  it('explains the chosen part, with its Khmer name when one is recorded',()=>{
    const t=vrPanelText(plough,'phal');
    expect(t.title).toContain('ផាល');expect(t.body).toContain('forged iron point');
    expect(t.eyebrow).toContain('1 / 6');
  });
  it('never asks the voice service to read more than it accepts',()=>{
    for(const entry of KHMER_LIFE)for(const part of [null,...entry.pois.map(p=>p.id)]){
      const {speech}=vrPanelText(entry,part);
      expect(speech.length,entry.id).toBeLessThanOrEqual(1500);expect(speech.length).toBeGreaterThan(0);
    }
    expect(vrPanelText(plough,null).speech).toContain('begins everything');
  });
});

describe('the panel beside the object',()=>{
  it('opens within reach of the eye, to the right, facing the visitor',()=>{
    const head=new Vector3(0,1.6,2.3),{position,yaw}=vrSidePanelPose(head,new Vector3(0,0,-1));
    expect(position[0]).toBeGreaterThan(.8);expect(position[2]).toBeLessThan(head.z);
    expect(Math.hypot(position[0]-head.x,position[2]-head.z)).toBeCloseTo(1.45);
    // Its front (+z turned by yaw) points back at the head.
    const front=new Vector3(0,0,1).applyAxisAngle(new Vector3(0,1,0),yaw);
    const back=new Vector3(head.x-position[0],0,head.z-position[2]).normalize();
    expect(front.dot(back)).toBeCloseTo(1);
  });
  it('still opens when the visitor looks straight down',()=>{
    expect(vrSidePanelPose(new Vector3(0,1.6,0),new Vector3(0,-1,0)).position.every(Number.isFinite)).toBe(true);
  });
});
