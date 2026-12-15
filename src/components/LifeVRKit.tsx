import {useEffect,useMemo,useRef,useState} from 'react';
import {useFrame} from '@react-three/fiber';
import {useXR,useXRStore} from '@react-three/xr';
import {Group,Vector3} from 'three';
import type {LifeEntry} from '../khmerLife';
import {GuideNarrator,type NarrationStatus} from '../lib/guideNarrator';
import {LIFE_VR,LIFE_VR_BOUNDS,VR_SCALE,vrPanelText,vrSidePanelPose,type VRSize} from '../lifeVR';
import {VRPageControls,VRPanelFrame} from './VRPanel';
import {VRSurface} from './VRSurface';
import {VRTeleport} from './VRTeleport';

export interface LifeVRKitProps {
  entry:LifeEntry;
  partId:string|null;
  onPart:(id:string|null)=>void;
  size:VRSize;
  onSize:(size:VRSize)=>void;
  onReset:()=>void;
  /** Previous (-1) or next (1) object, without leaving VR. */
  onStep:(step:1|-1)=>void;
  /** Changes when the visitor and object go back to their starting places. */
  resetKey:number;
}

/** Everything a headset visitor needs around one Khmer Life object. Renders
 * nothing on a flat screen, where the page itself has the same content. */
export function LifeVRKit(props:LifeVRKitProps) {
  const active=useXR(s=>s.session!=null&&s.mode==='immersive-vr');
  return active?<Kit {...props}/>:null;
}

function Kit(props:LifeVRKitProps) {
  const {entry,partId,size,resetKey}=props;
  const store=useXRStore(),[open,setOpen]=useState(true),[trips,setTrips]=useState(0),held=useRef(false);
  // Tapping the model itself also opens its explanation.
  useEffect(()=>{if(partId)setOpen(true);},[partId]);
  useFrame(()=>{
    const {session,inputSourceStates}=store.getState();
    const left=inputSourceStates.find(s=>s.type==='controller'&&s.inputSource.handedness==='left');
    const pressed=left?.type==='controller'&&left.gamepad['y-button']?.state==='pressed';
    if(session?.visibilityState==='visible'&&pressed&&!held.current)setOpen(v=>!v);
    held.current=!!pressed;
  });
  return <>
    <VRTeleport bounds={LIFE_VR_BOUNDS} onTravel={()=>setTrips(n=>n+1)}/>
    {open?<LifeVRPanel key={resetKey} {...props} trips={trips} onClose={()=>setOpen(false)}/>
      :<OpenMarker title={entry.name} height={.6+1.25*VR_SCALE[size]} onOpen={()=>setOpen(true)}/>}
  </>;
}

/** The way back to the panel for visitors using their hands. */
function OpenMarker({title,height,onOpen}:{title:string;height:number;onOpen:()=>void}) {
  const group=useRef<Group>(null),head=useMemo(()=>new Vector3(),[]);
  useFrame(({camera})=>{
    if(!group.current)return;
    camera.getWorldPosition(head);
    group.current.rotation.y=Math.atan2(head.x,head.z+.8);
  });
  return <group ref={group} position={[0,height,-.8]}><VRSurface variant="marker" title={title} width={.8} height={.14} onClick={onOpen}/></group>;
}

const PARTS_SHOWN=6;

function LifeVRPanel({entry,partId,onPart,size,onSize,onReset,onStep,trips,onClose}:LifeVRKitProps&{trips:number;onClose:()=>void}) {
  const store=useXRStore();
  const panel=useRef<Group>(null),placed=useRef(false);
  const v=useMemo(()=>({head:new Vector3(),forward:new Vector3()}),[]);
  const text=vrPanelText(entry,partId);
  const [page,setPage]=useState(0),[pages,setPages]=useState(1),[partPage,setPartPage]=useState(0);
  const [speech,setSpeech]=useState<NarrationStatus>('idle');
  const narrator=useMemo(()=>new GuideNarrator(setSpeech),[]);
  useEffect(()=>{setPage(0);narrator.stop();},[entry.id,partId,narrator]);
  useEffect(()=>{setPartPage(0);},[entry.id]);
  useEffect(()=>()=>narrator.dispose(),[narrator]);
  // It stays put as the visitor walks and looks, and comes along on a teleport.
  useEffect(()=>{placed.current=false;},[trips]);
  useFrame(({camera},_,frame)=>{
    // Only a headset frame carries the visitor's real head position.
    if(!frame||!panel.current||placed.current)return;
    camera.getWorldPosition(v.head);camera.getWorldDirection(v.forward);
    const pose=vrSidePanelPose(v.head,v.forward);
    panel.current.position.set(...pose.position);panel.current.rotation.set(0,pose.yaw,0);
    panel.current.visible=true;placed.current=true;
  });
  const speaking=speech==='loading'||speech==='speaking';
  const listen=()=>{if(speaking)narrator.stop();else void narrator.start(text.speech);};
  const partPages=Math.ceil(entry.pois.length/PARTS_SHOWN);
  const parts=entry.pois.slice(partPage*PARTS_SHOWN,(partPage+1)*PARTS_SHOWN);
  return <group ref={panel} visible={false} scale={.62}>
    <VRPanelFrame width={1.5} height={2.02}/>
    <group position={[-.16,.9,0]}><VRSurface variant="heading" title={text.eyebrow} width={1.03} height={.12}/></group>
    <group position={[.56,.9,0]}><VRSurface title="Close" width={.28} height={.12} onClick={onClose}/></group>
    <group position={[0,.39,0]}><VRSurface variant="board" title={text.title} body={text.body} footer={text.footer} width={1.38} height={.84} page={page} onPages={setPages}/></group>
    <group position={[0,-.125,0]}><VRPageControls page={Math.min(page,pages-1)} pages={pages} onPage={setPage} km={false}/></group>
    {parts.map((part,i)=><group key={part.id} position={[(i%3-1)*.465,-.29-Math.floor(i/3)*.145,0]}>
      <VRSurface title={part.title} width={.45} height={.13} active={part.id===partId} onClick={()=>onPart(part.id===partId?null:part.id)}/>
    </group>)}
    <group position={[-.465,-.61,0]}><VRSurface title={speech==='loading'?'Loading voice…':speech==='speaking'?'Stop reading':speech==='unavailable'?'No voice · retry':'Listen'} width={.45} height={.14} active={speaking} onClick={listen}/></group>
    <group position={[0,-.61,0]}><VRSurface title={size==='real'?'Bigger':'Real size'} width={.45} height={.14} onClick={()=>onSize(size==='real'?'bigger':'real')}/></group>
    <group position={[.465,-.61,0]}><VRSurface title="Reset" width={.45} height={.14} onClick={onReset}/></group>
    <group position={[-.465,-.77,0]}><VRSurface title="◀ Previous object" width={.45} height={.14} onClick={()=>onStep(-1)}/></group>
    <group position={[0,-.77,0]}><VRSurface title="Next object ▶" width={.45} height={.14} onClick={()=>onStep(1)}/></group>
    <group position={[.465,-.77,0]}><VRSurface title="Exit VR" width={.45} height={.14} onClick={()=>{void store.getState().session?.end().catch(()=>{});}}/></group>
    {partPages>1
      ?<group position={[0,-.92,0]}><VRSurface title={`More parts · ${partPage+1} / ${partPages}`} width={1.38} height={.12} onClick={()=>setPartPage(p=>(p+1)%partPages)}/></group>
      :<group position={[0,-.92,0]}><VRSurface variant="heading" title={`Y: hide panel · Right stick forward: teleport${LIFE_VR[entry.id]?.grab?' · Grip: pick up':''}`} width={1.38} height={.12}/></group>}
  </group>;
}

/** Shown in the scene while a model loads; page text is invisible in VR. */
export function VRLoading() {
  return <group position={[0,1.4,-.5]}><VRSurface variant="heading" title="Loading…" width={.8} height={.16}/></group>;
}
