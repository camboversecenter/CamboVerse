/**
 * Was this click a tap, or the end of a drag? On a flat screen R3F reports how
 * far the pointer moved. The XR pointer library throws when `delta` is read,
 * and a trigger pull there is always deliberate, so it counts as a tap.
 */
export function isTap(event:{readonly delta:number},limit:number):boolean {
  try{return event.delta<=limit;}catch{return true;}
}
