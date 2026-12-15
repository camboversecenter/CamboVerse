// @vitest-environment jsdom
import {afterEach,expect,it,vi} from 'vitest';
import {startPlay} from './labPlayMode';

let stop:(()=>void)|undefined;
afterEach(()=>{stop?.();stop=undefined;document.body.innerHTML='';});

it('tells the emulator the mouse is captured, without real pointer lock',()=>{
  const canvas=document.createElement('canvas'),changed=vi.fn(()=>document.pointerLockElement);
  document.addEventListener('pointerlockchange',changed);
  stop=startPlay(canvas);
  expect(changed).toHaveLastReturnedWith(canvas);
  stop();
  expect(changed).toHaveBeenCalledTimes(2);
  expect(document.pointerLockElement).not.toBe(canvas);
  document.removeEventListener('pointerlockchange',changed);
});

it('keeps trigger clicks away from the page buttons underneath, but lets the emulator hear them',()=>{
  const heard=vi.fn();window.addEventListener('mousedown',heard);
  stop=startPlay(document.createElement('canvas'));
  const shield=document.querySelector('.lab-vr-play')!;
  shield.dispatchEvent(new MouseEvent('mousedown',{bubbles:true}));
  expect(heard).toHaveBeenCalledOnce();
  const menu=new MouseEvent('contextmenu',{bubbles:true,cancelable:true});shield.dispatchEvent(menu);
  expect(menu.defaultPrevented).toBe(true);
  window.removeEventListener('mousedown',heard);
});

it('ends once on Esc and says so',()=>{
  const ended=vi.fn();
  stop=startPlay(document.createElement('canvas'),ended);
  window.dispatchEvent(new KeyboardEvent('keydown',{code:'KeyW'}));expect(ended).not.toHaveBeenCalled();
  window.dispatchEvent(new KeyboardEvent('keydown',{code:'Escape'}));
  stop();
  expect(ended).toHaveBeenCalledOnce();
  expect(document.querySelector('.lab-vr-play')).toBeNull();
});

it('keeps turning while the mouse rests at an edge, and stops away from it',()=>{
  vi.useFakeTimers();
  const moves:number[][]=[],record=(e:MouseEvent)=>{if(!e.isTrusted&&e.target===document)moves.push([e.movementX,e.movementY]);};
  document.addEventListener('mousemove',record);
  try{
    stop=startPlay(document.createElement('canvas'));
    const shield=document.querySelector('.lab-vr-play')!,at=(clientX:number,clientY:number)=>{shield.dispatchEvent(new MouseEvent('mousemove',{bubbles:true,clientX,clientY}));vi.advanceTimersByTime(50);};
    at(window.innerWidth/2,window.innerHeight/2);expect(moves).toHaveLength(0);
    at(window.innerWidth/2,window.innerHeight-2);
    expect(moves.length).toBeGreaterThan(1);expect(moves[0][0]).toBe(0);expect(moves[0][1]).toBeGreaterThan(0);
    shield.dispatchEvent(new MouseEvent('mouseleave'));const count=moves.length;
    vi.advanceTimersByTime(50);expect(moves).toHaveLength(count);
    at(1,window.innerHeight/2);expect(moves.at(-1)![0]).toBeLessThan(0);
    stop();const end=moves.length;vi.advanceTimersByTime(50);expect(moves).toHaveLength(end);
  }finally{document.removeEventListener('mousemove',record);vi.useRealTimers();}
});
