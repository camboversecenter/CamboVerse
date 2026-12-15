type Vec=[number,number,number];

/**
 * The floor a VR visitor stands on when they arrive. The headset adds their own
 * eye height on top, so ordinary scenes return y = 0; adding a standing height
 * here would make them float.
 */
export function vrArrival({overviewOnly=false,overviewCamera,walkStart,terrainWalking=false,aerial=false}:{
  overviewOnly?:boolean;overviewCamera?:Vec;walkStart?:Vec;terrainWalking?:boolean;aerial?:boolean;
}):Vec {
  if(overviewOnly&&overviewCamera)return [overviewCamera[0],overviewCamera[1]-1.6,overviewCamera[2]];
  if(walkStart)return [walkStart[0],walkStart[1]-1.25,walkStart[2]];
  return [0,0,terrainWalking?9.5:aerial?16:9];
}
