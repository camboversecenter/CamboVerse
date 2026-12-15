import {useMemo,useRef} from 'react';
import {useFrame} from '@react-three/fiber';
import {useXR,useXRStore} from '@react-three/xr';
import {Group,InstancedMesh,Matrix4,Quaternion,Vector3} from 'three';
import type {LabBounds} from '../labVRNavigation';
import {teleportLanding,teleportStick} from '../vrTeleport';

const DOTS=24;

/** Push the right stick forward to aim, let go to travel. With bare hands,
 * pinch at the ground instead. `VRRig` keeps walking and snap turning. */
export function VRTeleport({bounds,floor=0,onTravel}:{bounds:LabBounds;floor?:number;onTravel?:()=>void}) {
  const store=useXRStore(),hands=useXR(s=>s.inputSourceStates.some(i=>i.type==='hand'));
  const dots=useRef<InstancedMesh>(null),ring=useRef<Group>(null),aiming=useRef(false);
  const v=useMemo(()=>({matrix:new Matrix4(),from:new Vector3(),direction:new Vector3(),turn:new Quaternion(),size:new Vector3(),head:new Vector3()}),[]);
  // Move the playspace so the visitor's head, not its centre, ends up there.
  const travel=(to:Vector3)=>{
    const {origin}=store.getState();
    if(!origin)return;
    origin.position.x+=to.x-v.head.x;origin.position.z+=to.z-v.head.z;origin.updateMatrixWorld(true);
    onTravel?.();
  };
  useFrame(({camera},_,frame)=>{
    camera.getWorldPosition(v.head);
    const {session,inputSourceStates,origin,originReferenceSpace}=store.getState();
    const right=inputSourceStates.find(s=>s.type==='controller'&&s.inputSource.handedness==='right');
    const stick=right?.type==='controller'?right.gamepad['xr-standard-thumbstick']:undefined;
    const focused=session?.visibilityState==='visible';
    const next=focused&&stick?teleportStick(aiming.current,stick.xAxis??0,stick.yAxis??0):{aiming:false,go:false};
    const pose=(next.aiming||next.go)&&right&&originReferenceSpace?frame?.getPose(right.inputSource.targetRaySpace,originReferenceSpace):undefined;
    aiming.current=next.aiming;
    let landing:Vector3|undefined,points:Vector3[]=[];
    if(pose&&origin){
      origin.updateWorldMatrix(true,false);
      v.matrix.fromArray(pose.transform.matrix).premultiply(origin.matrixWorld).decompose(v.from,v.turn,v.size);
      ({points,landing}=teleportLanding(v.from,v.direction.set(0,0,-1).applyQuaternion(v.turn),floor,bounds));
      if(next.go&&landing)travel(landing);
    }
    const show=next.aiming&&points.length>1;
    if(dots.current){
      dots.current.visible=show;
      if(show){
        for(let i=0;i<DOTS;i++){
          const at=points[Math.min(points.length-1,Math.round((i+1)*(points.length-1)/DOTS))];
          dots.current.setMatrixAt(i,v.matrix.makeTranslation(at.x,at.y,at.z));
        }
        dots.current.instanceMatrix.needsUpdate=true;
      }
    }
    if(ring.current){ring.current.visible=show&&!!landing;if(landing)ring.current.position.set(landing.x,floor+.04,landing.z);}
  });
  return <>
    <instancedMesh ref={dots} args={[undefined,undefined,DOTS]} visible={false} frustumCulled={false} pointerEvents="none">
      <sphereGeometry args={[.014,8,6]}/><meshBasicMaterial color="#ffe49a" toneMapped={false}/>
    </instancedMesh>
    <group ref={ring} visible={false} pointerEvents="none">
      <mesh rotation={[-Math.PI/2,0,0]}><ringGeometry args={[.24,.32,32]}/><meshBasicMaterial color="#ffdc75" toneMapped={false}/></mesh>
    </group>
    {hands&&<mesh rotation={[-Math.PI/2,0,0]} position={[(bounds[0]+bounds[1])/2,floor+.02,(bounds[2]+bounds[3])/2]} onClick={e=>{e.stopPropagation();travel(e.point);}}>
      <planeGeometry args={[bounds[1]-bounds[0],bounds[3]-bounds[2]]}/><meshBasicMaterial transparent opacity={0} depthWrite={false}/>
    </mesh>}
  </>;
}
