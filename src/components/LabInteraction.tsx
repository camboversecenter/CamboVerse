import {createContext, useCallback, useContext, useEffect, useMemo, useRef, type ReactNode, type RefObject} from 'react';
import {useFrame} from '@react-three/fiber';
import {useXRStore} from '@react-three/xr';
import {BoxHelper, Group, Object3D} from 'three';
import {LabManipulation, type GrabOptions} from '../labManipulation';

const Context = createContext<LabManipulation | null>(null);
export const useLabInteraction = () => useContext(Context);

/** Seconds a pinch is held before it means "pick up" rather than "select". */
const PINCH_HOLD=.35;

/** `hands`: a held pinch also picks things up, for visitors without controllers. */
export function LabInteractionProvider({children, hands: allowHands = false}: {children: ReactNode; hands?: boolean}) {
  const engine = useMemo(() => new LabManipulation(), []), store = useXRStore();
  const outlines = useMemo(()=>[new BoxHelper(new Group(), '#e5cb78'),new BoxHelper(new Group(), '#e5cb78')],[]);
  const poses = useMemo(()=>new Map<string,{grip:Object3D;ray:Object3D}>(),[]);
  useEffect(()=>()=>outlines.forEach(h=>{h.geometry.dispose();h.material.dispose();}),[outlines]);
  useEffect(() => () => engine.cancel(), [engine]);
  // Bare hands have no grip button; the session reports each pinch instead.
  const pinches = useMemo(()=>new Map<XRInputSource,number>(),[]), listening = useRef<XRSession>();
  const [pinch, unpinch] = useMemo(()=>[
    (e: XRInputSourceEvent)=>{pinches.set(e.inputSource,0);},
    (e: XRInputSourceEvent)=>{pinches.delete(e.inputSource);},
  ],[pinches]);
  const listen = useCallback((session?: XRSession)=>{
    if(listening.current===session)return;
    listening.current?.removeEventListener('selectstart',pinch);listening.current?.removeEventListener('selectend',unpinch);
    pinches.clear();listening.current=session;
    session?.addEventListener('selectstart',pinch);session?.addEventListener('selectend',unpinch);
  },[pinch,unpinch,pinches]);
  useEffect(()=>()=>listen(undefined),[listen]);
  // Run before locomotion so a grip used for a tool never also starts sprinting.
  useFrame((_, dt, frame) => {
    const {session, inputSourceStates, origin, originReferenceSpace} = store.getState();
    origin?.updateWorldMatrix(true,false);
    if(allowHands){listen(session);for(const [source,time] of pinches)pinches.set(source,time+dt);}
    const hands=inputSourceStates.filter(s=>s.type==='controller'||(allowHands&&s.type==='hand')).map(s=>{
      let pair=poses.get(s.id);
      if(!pair){pair={grip:new Object3D(),ray:new Object3D()};pair.grip.matrixAutoUpdate=false;pair.ray.matrixAutoUpdate=false;poses.set(s.id,pair);}
      const apply=(object:Object3D,space?:XRSpace)=>{
        const pose=space&&originReferenceSpace&&frame?.getPose(space,originReferenceSpace);
        if(!pose)return undefined;
        object.matrix.fromArray(pose.transform.matrix);
        if(origin)object.matrix.premultiply(origin.matrixWorld);
        object.updateWorldMatrix(false,false);return object;
      };
      // Selection follows the visible target ray. Wrist rotation follows grip
      // space; the visual controller model is not a reliable pointing transform.
      const ray=apply(pair.ray,s.inputSource.targetRaySpace);
      return {id:s.id,handedness:s.inputSource.handedness,object:ray ? apply(pair.grip,s.inputSource.gripSpace) : undefined,rayObject:ray,
        pressed:s.type==='controller'?s.gamepad['xr-standard-squeeze']?.state==='pressed':(pinches.get(s.inputSource)??0)>PINCH_HOLD};
    });
    for(const id of poses.keys())if(!hands.some(h=>h.id===id))poses.delete(id);
    engine.step(hands, dt, !!session && session.visibilityState === 'visible');
    const targets=engine.targets();
    outlines.forEach((outline,i)=>{outline.visible=!!targets[i];if(targets[i])outline.setFromObject(targets[i]);});
  }, -0.5);
  return <Context.Provider value={engine}>{children}{outlines.map((outline,i)=><primitive key={i} object={outline} pointerEvents="none"/>)}</Context.Provider>;
}

export function useLabGrabbable(ref: RefObject<Object3D>, enabled = true, options: GrabOptions = {}, resetKey?: unknown) {
  const engine = useLabInteraction(), latest = useRef(options);
  latest.current = options;
  useEffect(() => {
    if (engine && ref.current && enabled) return engine.register(ref.current, () => latest.current);
  }, [engine, ref, enabled, resetKey]);
  return () => engine?.isHeld(ref.current) ?? false;
}

export function LabMovable({children, position, scale = 1, resetKey, floating=false}: {children: ReactNode; position: [number, number, number]; scale?: number; resetKey?: unknown; floating?:boolean}) {
  const ref = useRef<Group>(null);
  useLabGrabbable(ref, true, floating ? {floating:true,scaleRange:[scale*.5,scale*3]} : {}, resetKey);
  return <group ref={ref} position={position} scale={scale}>{children}</group>;
}
