/**
 * Khmer Life in a headset: which objects use the shared VR layer, how big they
 * stand, and what their panel says. Pure data and maths; the components are in
 * `components/LifeVRKit.tsx`.
 */
import type {Box3,Vector3} from 'three';
import type {LifeEntry} from './khmerLife';
import type {LabBounds} from './labVRNavigation';

/** Pilot objects, in the order Next visits them. Their models are authored in
 * metres. `grab`: light enough in life to be picked up. */
export const LIFE_VR:Record<string,{grab:boolean}>={
  neangkoal:{grab:true},
  'roteh-koh':{grab:false},
};

export type VRSize='real'|'bigger';
export const VR_SCALE:Record<VRSize,number>={real:1,bigger:2};

/** Objects keep their near side at z = 0, so this is the viewing distance. */
export const LIFE_VR_START:[number,number,number]=[0,0,2.5];
/** The swept ground of the village yard, short of the fields and fence. */
export const LIFE_VR_BOUNDS:LabBounds=[-9,9,-8,10];

/** Stand an object on the ground, centred, with its near side fixed. */
export function vrPlacement(box:Box3,size:VRSize,lift:number):{scale:number;position:[number,number,number]} {
  const scale=VR_SCALE[size];
  return {scale,position:[-(box.min.x+box.max.x)/2*scale,-box.min.y*scale+lift+.02,-box.max.z*scale]};
}

export function vrNeighbour(id:string,step:1|-1):string {
  const ids=Object.keys(LIFE_VR);
  return ids[(ids.indexOf(id)+step+ids.length)%ids.length];
}

export interface VRPanelText {eyebrow:string;title:string;body:string;footer:string;/** What Listen reads. */speech:string}

/** The voice service refuses longer texts (`worker/guideVoice.ts`). */
const LONGEST_SPEECH=1500;

/** The same words as the flat page, arranged for one panel. */
export function vrPanelText(entry:LifeEntry,partId:string|null):VRPanelText {
  const index=entry.pois.findIndex(p=>p.id===partId),part=entry.pois[index];
  const footer=entry.provenance?.tool??'';
  if(part)return {
    speech:`${part.title}. ${part.info}`.slice(0,LONGEST_SPEECH),
    eyebrow:`${entry.name} · part ${index+1} / ${entry.pois.length}`,
    title:part.khmer?`${part.khmer} · ${part.title}`:part.title,
    body:part.info||'This part has not been written up yet.',footer,
  };
  const story=`${entry.name}, ${entry.english}. ${entry.story}`;
  return {
    speech:story.length<=LONGEST_SPEECH?story:`${entry.name}. ${entry.blurb}`.slice(0,LONGEST_SPEECH),
    eyebrow:entry.category,
    title:`${entry.khmer} · ${entry.name}`,
    body:[`${entry.english}. ${entry.story}`,
      entry.utilities.length?`Good to know\n${entry.utilities.map(u=>`• ${u}`).join('\n')}`:'',
      entry.origin?`Where it is from\n${entry.origin}`:''].filter(Boolean).join('\n\n'),
    footer,
  };
}

/** Where the panel opens: to the right of where the visitor is looking, within
 * easy reach of the eye, turned to face them. Taken once per opening; it never
 * follows the head, and it leaves the object in clear view. */
export function vrSidePanelPose(head:Vector3,forward:Vector3):{position:[number,number,number];yaw:number} {
  const flat=Math.hypot(forward.x,forward.z);
  const heading=flat>.001?Math.atan2(forward.x,-forward.z):0;
  const angle=heading+55*Math.PI/180,x=Math.sin(angle),z=-Math.cos(angle);
  return {position:[head.x+x*1.45,head.y-.12,head.z+z*1.45],yaw:Math.atan2(-x,-z)};
}
