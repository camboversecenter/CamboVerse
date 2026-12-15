import {describe, expect, it, vi} from 'vitest';
import {BoxGeometry, Group, Mesh, MeshBasicMaterial, Vector3} from 'three';
import {LabManipulation, sliderDecimals, sliderValue, type LabHand} from './labManipulation';

function fixture() {
  const engine=new LabManipulation(), room=new Group(), hand=new Group(), object=new Group();
  room.position.set(2,1,3);room.rotation.y=.6;room.add(hand,object);
  object.position.set(0,0,-.6);object.add(new Mesh(new BoxGeometry(.2,.2,.2),new MeshBasicMaterial()));
  room.updateMatrixWorld(true);
  const release=vi.fn(), move=vi.fn();
  const unregister=engine.register(object,()=>({onRelease:release,onMove:move}));
  const controller:LabHand={id:'left',handedness:'left',object:hand,pressed:false};
  return {engine,room,hand,object,controller,release,move,unregister};
}

describe('hands-on lab controller interaction',()=>{
  it('lifts a large object from where it stands instead of pulling it into the visitor',()=>{
    const f=fixture();f.unregister();
    f.object.position.set(0,0,-2);f.room.updateMatrixWorld(true);
    f.engine.register(f.object,()=>({floating:true,large:true}));
    f.controller.pressed=true;f.engine.step([f.controller],1/60);
    expect(f.engine.isHeld(f.object)).toBe(true);
    expect(f.object.position.z).toBeCloseTo(-2);
    f.hand.position.y=.3;f.engine.step([f.controller],1/60);
    expect(f.object.position.y).toBeCloseTo(.3);
  });
  it.each([[true,true],[undefined,false]])('reaches across the yard only for a large object (large: %s)',(large,reached)=>{
    const f=fixture();f.unregister();
    f.object.position.set(0,0,-4.5);f.room.updateMatrixWorld(true);
    f.engine.register(f.object,()=>({floating:true,large}));
    f.controller.pressed=true;f.engine.step([f.controller],1/60);
    expect(f.engine.isHeld(f.object)).toBe(reached);
  });
  it.each(['left','right'])('resizes a floating organ and keeps its pose when %s releases first', first=>{
    const f=fixture();
    f.unregister(); f.engine.register(f.object,()=>({floating:true,scaleRange:[.5,3],onRelease:f.release}));
    const right=new Group(); f.room.add(right); right.position.x=.2;
    const helper:LabHand={id:'right',handedness:'right',object:right,pressed:false};
    const tick=()=>f.engine.step([f.controller,helper],1/60);
    f.controller.pressed=true; tick(); helper.pressed=true; tick();
    right.position.x=.4; tick(); expect(f.object.scale.x).toBeCloseTo(2);
    right.position.x=2; tick(); expect(f.object.scale.x).toBeCloseTo(3);
    right.position.x=.02; tick(); expect(f.object.scale.x).toBeCloseTo(.5);
    right.position.x=.3; tick(); expect(f.engine.ownsGrip('right')).toBe(true);
    const released=first==='left'?f.controller:helper;
    const remaining=first==='left'?helper:f.controller;
    released.pressed=false; tick(); expect(f.object.scale.x).toBeCloseTo(1.5);
    const position=f.object.position.clone();
    remaining.object!.position.y+=.3; tick();
    expect(f.object.position.y-position.y).toBeCloseTo(.3);
    remaining.pressed=false; tick();
    expect(f.object.position.y-position.y).toBeCloseTo(.3);
    expect(f.object.scale.x).toBeCloseTo(1.5);
    expect(f.release).toHaveBeenCalledTimes(1);
  });
  it('restores the last floating pose when a controller loses tracking during scaling',()=>{
    const f=fixture(), home=f.object.position.clone();
    f.unregister(); f.engine.register(f.object,()=>({floating:true,scaleRange:[.5,3]}));
    const right=new Group(); f.room.add(right);right.position.x=.2;
    const helper:LabHand={id:'right',handedness:'right',object:right,pressed:true};
    f.controller.pressed=true; f.engine.step([f.controller,helper],1/60);
    right.position.x=.4; f.engine.step([f.controller,helper],1/60);
    f.engine.step([f.controller],1/60);
    expect(f.engine.isHeld(f.object)).toBe(false);
    expect(f.object.position.distanceTo(home)).toBeLessThan(1e-8);
    expect(f.object.scale.x).toBeCloseTo(1);
  });
  it('moves and rotates a grabbed object through transformed parents, then returns it',()=>{
    const f=fixture();const home=f.object.position.clone();
    f.engine.step([f.controller],1/60);f.controller.pressed=true;f.engine.step([f.controller],1/60);
    expect(f.engine.isHeld(f.object)).toBe(true);expect(f.engine.ownsGrip('left')).toBe(true);
    f.hand.position.x=.25;f.hand.rotation.y=.4;f.engine.step([f.controller],1/60);
    expect(f.object.position.x).toBeCloseTo(.25-.6*Math.sin(.4));
    expect(f.object.position.z).toBeCloseTo(-.6*Math.cos(.4));expect(f.object.rotation.y).toBeCloseTo(.4);
    f.controller.pressed=false;f.engine.step([f.controller],1/60);
    expect(f.release).toHaveBeenCalledTimes(1);expect(f.release.mock.calls[0][1]).toBe(false);
    expect(f.object.position.distanceTo(home)).toBeLessThan(1e-10);expect(f.engine.ownsGrip('left')).toBe(false);
  });
  it('supports independent hands and never assigns one object to both',()=>{
    const f=fixture(), right=new Group();f.room.add(right);
    const r:LabHand={id:'right',handedness:'right',object:right,pressed:true};
    f.controller.pressed=true;f.engine.step([f.controller,r],1/60);
    expect(f.engine.ownsGrip('left')).toBe(true);expect(f.engine.ownsGrip('right')).toBe(false);
    f.engine.step([r],1/60);expect(f.release).toHaveBeenCalledTimes(1);
    // A held squeeze must be released before it can acquire a newly available object.
    expect(f.engine.isHeld(f.object)).toBe(false);
    r.pressed=false;f.engine.step([r],1/60);r.pressed=true;f.engine.step([r],1/60);
    expect(f.engine.ownsGrip('right')).toBe(true);
  });
  it('cancels on tracking loss, blur, hidden tools and open menus without resuming on a held grip',()=>{
    const f=fixture();f.controller.pressed=true;f.engine.step([f.controller],1/60);
    f.engine.step([f.controller],1/60,false);expect(f.release.mock.calls[0][1]).toBe(true);
    expect(f.engine.ownsGrip('left')).toBe(true); // cancelling a tool must not turn its held grip into sprint
    f.engine.step([f.controller],1/60,true);expect(f.engine.isHeld(f.object)).toBe(false);
    f.controller.pressed=false;f.engine.step([f.controller],1/60);f.controller.pressed=true;
    expect(f.engine.ownsGrip('left')).toBe(false);
    f.engine.blocked=true;f.engine.step([f.controller],1/60);expect(f.engine.isHeld(f.object)).toBe(false);
    f.engine.blocked=false;f.controller.pressed=false;f.engine.step([f.controller],1/60);
    f.room.visible=false;f.controller.pressed=true;f.engine.step([f.controller],1/60);expect(f.engine.isHeld(f.object)).toBe(false);
  });
  it('returns a tool when it is unmounted and does not call its old callback again',()=>{
    const f=fixture();f.controller.pressed=true;f.engine.step([f.controller],1/60);
    f.unregister();f.engine.step([f.controller],1/60);f.engine.cancel();
    expect(f.release).toHaveBeenCalledTimes(1);expect(f.release.mock.calls[0][1]).toBe(true);
  });
  it('brings a distant tool within reach and limits suspended-frame dosing time',()=>{
    const f=fixture();f.object.position.z=-2;f.controller.pressed=true;f.engine.step([f.controller],20);
    expect(f.object.getWorldPosition(new Vector3()).distanceTo(f.hand.getWorldPosition(new Vector3()))).toBeCloseTo(.55);
    expect(f.move.mock.calls[0][1]).toBe(.05);
  });
  it('grabs a nearby tool even when the controller ray points away, and ignores distant tools',()=>{
    const f=fixture();f.hand.position.set(.19,0,-.6);f.hand.rotation.y=-Math.PI/2;
    f.controller.pressed=true;f.engine.step([f.controller],1/60);
    expect(f.engine.isHeld(f.object)).toBe(true);
    f.controller.pressed=false;f.engine.step([f.controller],1/60);
    f.hand.position.set(.5,0,-.6);f.controller.pressed=true;f.engine.step([f.controller],1/60);
    expect(f.engine.isHeld(f.object)).toBe(false);
  });
  it('clamps and quantizes slider input outside the rail',()=>{
    expect(sliderValue(-2,5,85,5)).toBe(5);expect(sliderValue(2,5,85,5)).toBe(85);
    expect(sliderValue(.51,5,85,5)).toBe(45);
  });
  it('keeps enough decimal places for precise experiment settings',()=>{
    expect(sliderDecimals(1)).toBe(0);expect(sliderDecimals(.1)).toBe(1);
    expect(sliderDecimals(.01)).toBe(2);expect(sliderDecimals(.25)).toBe(2);
    expect(sliderDecimals(1e-7)).toBe(7);
  });
});
