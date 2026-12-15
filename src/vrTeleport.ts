import {Vector3} from 'three';
import type {LabBounds} from './labVRNavigation';

const SPEED=6,GRAVITY=9.8,STEP=.05,LONGEST=2.5;

/** The curve a tossed ball would follow from the controller, and where it
 * touches the floor. No landing is offered outside the scene. */
export function teleportLanding(from:Vector3,direction:Vector3,floor:number,bounds:LabBounds):{points:Vector3[];landing?:Vector3} {
  const velocity=direction.clone().normalize().multiplyScalar(SPEED);
  const at=(t:number)=>new Vector3(from.x+velocity.x*t,from.y+velocity.y*t-GRAVITY*t*t/2,from.z+velocity.z*t);
  // Time at which the curve meets the floor.
  const end=(velocity.y+Math.sqrt(Math.max(0,velocity.y**2+2*GRAVITY*(from.y-floor))))/GRAVITY;
  const points:Vector3[]=[];
  for(let t=0;t<Math.min(end,LONGEST);t+=STEP)points.push(at(t));
  if(end>LONGEST)return {points};
  const landing=at(end);landing.y=floor;points.push(landing);
  const inside=landing.x>=bounds[0]&&landing.x<=bounds[1]&&landing.z>=bounds[2]&&landing.z<=bounds[3];
  return inside?{points,landing}:{points};
}

/** Right stick: push forward to aim, let go to travel, pull back to cancel.
 * Sideways stays with snap turning. */
export function teleportStick(aiming:boolean,x:number,y:number):{aiming:boolean;go:boolean} {
  if(!aiming)return {aiming:y<-.7&&Math.abs(x)<.5,go:false};
  if(y>.4)return {aiming:false,go:false};
  return y<-.3?{aiming:true,go:false}:{aiming:false,go:true};
}
