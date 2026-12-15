// @vitest-environment jsdom
import {act,createElement} from 'react';
import {Simulate} from 'react-dom/test-utils';
import {createRoot} from 'react-dom/client';
import {expect,it,vi} from 'vitest';
import {LabVRSimulator} from './LabVRSimulator';

it('sends held trigger and thumbstick input to the emulated controllers and releases them on blur',async()=>{
  vi.stubGlobal('IS_REACT_ACT_ENVIRONMENT',true);
  const left={updateButtonValue:vi.fn(),updateAxes:vi.fn()},right={updateButtonValue:vi.fn(),updateAxes:vi.fn()};
  const device={controllers:{left,right}},state={emulator:device,session:{}};
  const store={getState:()=>state,subscribe:()=>()=>{}};
  const host=document.createElement('div'),root=createRoot(host);document.body.append(host);
  try{
    await act(async()=>root.render(createElement(LabVRSimulator,{store:store as never})));
    expect(document.querySelector('.lab-vr-simulator-hands')).toBeNull();
    await act(async()=>(document.querySelector('.lab-vr-simulator-toggle') as HTMLButtonElement).click());
    expect(document.querySelector('[role=status]')?.textContent).toContain('active');
    const sections=document.querySelectorAll('.lab-vr-simulator section');
    const get=(side:number,label:string)=>Array.from(sections[side].querySelectorAll('button')).find(b=>b.textContent===label)!;
    await act(async()=>Simulate.keyDown(get(1,'Trigger'),{key:' '}));
    expect(right.updateButtonValue).toHaveBeenCalledWith('trigger',1);
    await act(async()=>Simulate.keyUp(get(1,'Trigger'),{key:' '}));
    expect(right.updateButtonValue).toHaveBeenCalledWith('trigger',0);
    await act(async()=>Simulate.keyDown(get(0,'↑'),{key:'Enter'}));
    expect(left.updateAxes).toHaveBeenCalledWith('thumbstick',0,-1);
    await act(async()=>window.dispatchEvent(new Event('blur')));
    expect(left.updateAxes).toHaveBeenLastCalledWith('thumbstick',0,0);
    expect(right.updateButtonValue).toHaveBeenCalledWith('squeeze',0);
  }finally{await act(async()=>root.unmount());host.remove();vi.unstubAllGlobals();}
});

it('shows nothing on the page before VR, then offers mouse and keyboard play',async()=>{
  vi.stubGlobal('IS_REACT_ACT_ENVIRONMENT',true);
  const devUICanvas=document.createElement('canvas'),pad={updateButtonValue:vi.fn(),updateAxes:vi.fn()};
  const device={controllers:{left:pad,right:pad},devui:{devUICanvas}};
  let state:{emulator:unknown;session?:object}={emulator:device},changed=(_:typeof state)=>{};
  const store={getState:()=>state,subscribe:(f:typeof changed)=>{changed=f;return()=>{};}};
  const host=document.createElement('div'),root=createRoot(host);document.body.append(host);
  const controls=()=>document.querySelector('.lab-vr-simulator-hands'),button=(text:string)=>[...document.querySelectorAll('.lab-vr-simulator button')].find(b=>b.textContent!.includes(text)) as HTMLButtonElement|undefined;
  try{
    await act(async()=>root.render(createElement(LabVRSimulator,{store:store as never})));
    expect(document.querySelector('.lab-vr-simulator')).toBeNull();
    state={emulator:device,session:{}};await act(async()=>changed(state));
    expect(controls()).toBeFalsy();
    expect(document.querySelector('.lab-vr-simulator')!.textContent).toContain('Click: trigger');
    await act(async()=>button('Play')!.click());expect(document.pointerLockElement).toBe(devUICanvas);
    expect(button('Play')).toBeFalsy();expect(button('PC VR test')).toBeFalsy();expect(document.querySelector('.lab-vr-simulator')!.textContent).toBe('Esc: free the mouse');
    await act(async()=>window.dispatchEvent(new KeyboardEvent('keydown',{code:'Escape'})));expect(button('Play')).toBeTruthy();
    await act(async()=>button('Play')!.click());
    state={emulator:device};await act(async()=>changed(state));expect(document.pointerLockElement).not.toBe(devUICanvas);
    state={emulator:device,session:{}};await act(async()=>changed(state));
    await act(async()=>button('PC VR test')!.click());expect(controls()).toBeTruthy();
  }finally{await act(async()=>root.unmount());host.remove();vi.unstubAllGlobals();}
});

it('still says why the simulator could not start',async()=>{
  vi.stubGlobal('IS_REACT_ACT_ENVIRONMENT',true);
  const store={getState:()=>({}),subscribe:()=>()=>{}},host=document.createElement('div'),root=createRoot(host);
  try{
    await act(async()=>root.render(createElement(LabVRSimulator,{store:store as never,error:'No WebXR'})));
    expect(document.querySelector('[role=status]')?.textContent).toContain('No WebXR');
  }finally{await act(async()=>root.unmount());vi.unstubAllGlobals();}
});
