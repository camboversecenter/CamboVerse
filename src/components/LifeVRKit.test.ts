// @vitest-environment jsdom
import {afterEach,beforeEach,describe,expect,it,vi} from 'vitest';
import {act,createElement,useState} from 'react';
import {createRoot,type Root} from 'react-dom/client';
import {Euler,PerspectiveCamera,Vector3} from 'three';
import {KHMER_LIFE} from '../khmerLife';
import type {VRSize} from '../lifeVR';
import {LifeVRKit} from './LifeVRKit';

const mock=vi.hoisted(()=>({frames:new Set<(s:unknown,dt:number,frame:unknown)=>void>(),sources:[] as unknown[],narrate:vi.fn(),
  session:{visibilityState:'visible',end:vi.fn(async()=>{})} as {visibilityState:string;end:()=>Promise<void>}|undefined,mode:'immersive-vr'}));
vi.mock('@react-three/fiber',async()=>{const React=await import('react');return {useFrame:(f:(s:unknown,dt:number,frame:unknown)=>void)=>{React.useEffect(()=>{mock.frames.add(f);return()=>{mock.frames.delete(f);};},[f]);}};});
vi.mock('@react-three/xr',()=>({useXR:(pick:(s:unknown)=>unknown)=>pick({session:mock.session,mode:mock.mode}),
  useXRStore:()=>({getState:()=>({session:mock.session,inputSourceStates:mock.sources})})}));
vi.mock('./VRTeleport',()=>({VRTeleport:({onTravel}:{onTravel:()=>void})=>createElement('button',{onClick:onTravel},'teleported')}));
vi.mock('./VRPanel',()=>({VRPanelFrame:()=>null,VRPageControls:()=>null}));
vi.mock('./VRSurface',()=>({VRSurface:({title,body,eyebrow,onClick,disabled}:{title:string;body?:string;eyebrow?:string;onClick?:()=>void;disabled?:boolean})=>
  createElement(onClick?'button':'div',{onClick,disabled},eyebrow,title,body)}));
vi.mock('../lib/guideNarrator',()=>({GuideNarrator:class {stop=vi.fn();dispose=vi.fn();start=mock.narrate;}}));

const plough=KHMER_LIFE.find(a=>a.id==='neangkoal')!;
const onStep=vi.fn(),onReset=vi.fn();
let host:HTMLDivElement,root:Root,y:{state:string};
const camera=new PerspectiveCamera();camera.position.set(0,1.6,2.3);
const tick=()=>{for(const frame of [...mock.frames])frame({camera},1/60,{});};
const button=(label:string)=>Array.from(host.querySelectorAll('button')).find(b=>b.textContent===label);
function Page(){
  const [partId,onPart]=useState<string|null>(null),[size,onSize]=useState<VRSize>('real');
  return createElement('div',null,createElement('button',{onClick:()=>onPart('handle')},'tap the handle'),
    createElement(LifeVRKit,{entry:plough,partId,onPart,size,onSize,onReset,onStep,resetKey:0}));
}
beforeEach(async()=>{
  vi.stubGlobal('IS_REACT_ACT_ENVIRONMENT',true);vi.clearAllMocks();
  mock.session={visibilityState:'visible',end:vi.fn(async()=>{})};mock.mode='immersive-vr';
  y={state:'default'};mock.sources=[{type:'controller',inputSource:{handedness:'left'},gamepad:{'y-button':y}}];
  const positions=new WeakMap<HTMLElement,Vector3>(),rotations=new WeakMap<HTMLElement,Euler>();
  Object.defineProperty(HTMLElement.prototype,'position',{configurable:true,get(){if(!positions.has(this))positions.set(this,new Vector3());return positions.get(this);}});
  Object.defineProperty(HTMLElement.prototype,'rotation',{configurable:true,get(){if(!rotations.has(this))rotations.set(this,new Euler());return rotations.get(this);}});
  host=document.createElement('div');document.body.append(host);root=createRoot(host);
  await act(async()=>root.render(createElement(Page)));
});
afterEach(async()=>{await act(async()=>root.unmount());host.remove();vi.unstubAllGlobals();
  Reflect.deleteProperty(HTMLElement.prototype,'position');Reflect.deleteProperty(HTMLElement.prototype,'rotation');});

describe('Khmer Life in the headset',()=>{
  it('greets the visitor with the object, its story and a button for every part',()=>{
    expect(host.textContent).toContain('នង្គ័ល · Neangkoal');expect(host.textContent).toContain('begins everything');
    for(const part of plough.pois)expect(button(part.title),part.title).toBeTruthy();
  });
  it('only offers to pick up what can be picked up',async()=>{
    expect(host.textContent).toContain('Grip: pick up');
    const cart=KHMER_LIFE.find(a=>a.id==='roteh-koh')!,nothing=()=>{};
    await act(async()=>root.render(createElement(LifeVRKit,{entry:cart,partId:null,onPart:nothing,size:'real',onSize:nothing,onReset:nothing,onStep:nothing,resetKey:0})));
    expect(host.textContent).toContain('teleport');expect(host.textContent).not.toContain('Grip');
  });
  it('explains a part chosen on the panel, and returns to the object when chosen again',async()=>{
    await act(async()=>button('The sole')!.click());
    expect(host.textContent).toContain('part 2 / 6');expect(host.textContent).toContain('bottom of the furrow');
    await act(async()=>button('The sole')!.click());expect(host.textContent).toContain('begins everything');
  });
  it('hides and shows with Y, and opens again when a part of the model is tapped',async()=>{
    await act(async()=>{y.state='pressed';tick();});expect(button('Close')).toBeFalsy();
    await act(async()=>{y.state='default';tick();y.state='pressed';tick();});expect(button('Close')).toBeTruthy();
    await act(async()=>button('Close')!.click());expect(button('Close')).toBeFalsy();
    await act(async()=>button('tap the handle')!.click());
    expect(button('Close')).toBeTruthy();expect(host.textContent).toContain('steered one-handed');
  });
  it('can be opened without a Y button, for visitors using their hands',async()=>{
    await act(async()=>button('Close')!.click());await act(async()=>button('Neangkoal')!.click());
    expect(button('Close')).toBeTruthy();
  });
  it('brings the panel along after a teleport, but not when the head merely moves',async()=>{
    const frame=()=>[...host.querySelectorAll('group')].find(g=>g.getAttribute('scale'))! as unknown as {position:Vector3};
    const away=()=>Math.hypot(frame().position.x-camera.position.x,frame().position.z-camera.position.z);
    tick();expect(away()).toBeCloseTo(1.45);
    camera.position.set(3,1.6,-2);tick();expect(away()).toBeGreaterThan(2);
    await act(async()=>button('teleported')!.click());tick();expect(away()).toBeCloseTo(1.45);
    camera.position.set(0,1.6,2.3);
  });
  it('changes size, moves on, resets, reads aloud and leaves VR',async()=>{
    await act(async()=>button('Bigger')!.click());expect(button('Real size')).toBeTruthy();
    await act(async()=>button('Next object ▶')!.click());expect(onStep).toHaveBeenLastCalledWith(1);
    await act(async()=>button('◀ Previous object')!.click());expect(onStep).toHaveBeenLastCalledWith(-1);
    await act(async()=>button('Reset')!.click());expect(onReset).toHaveBeenCalledOnce();
    await act(async()=>button('Listen')!.click());expect(mock.narrate.mock.calls[0][0]).toContain('begins everything');
    await act(async()=>button('Exit VR')!.click());expect(mock.session!.end).toHaveBeenCalledOnce();
  });
  it('shows nothing on a flat screen or in AR',async()=>{
    for(const [session,mode] of [[undefined,null],[mock.session,'immersive-ar']] as const){
      mock.session=session;mock.mode=mode as string;
      await act(async()=>root.render(createElement('div',{key:String(mode)},createElement(Page))));
      expect(button('Close')).toBeFalsy();
    }
  });
});
