import { useMemo } from 'react';
import { WAT, villageHouses } from './layout';

export function VillageNight({ night }: { night: boolean }) {
  const stars = useMemo(() => {
    const positions=[];
    for(let i=0;i<100;i++) {
      const a=i*2.399963, y=20+(i%29)*1.7, r=60+(i%13);
      positions.push(Math.cos(a)*r,y,Math.sin(a)*r);
    }
    return new Float32Array(positions);
  },[]);
  return <group>
    {villageHouses.map(({lamp:[x,y,z]},i) => {
      // A lantern on the wall beside the door at the top of the stair.
      return <group key={i} position={[x,y,z]}>
        <mesh><boxGeometry args={[.18,.3,.18]} /><meshStandardMaterial color="#e6be75" emissive="#ffa541" emissiveIntensity={night?3:0} /></mesh>
        {night && <mesh rotation={[-Math.PI/2,0,0]} position={[0,.08-y,0]}><circleGeometry args={[1.65,16]} /><meshBasicMaterial color="#f4b656" transparent opacity={.13} depthWrite={false} /></mesh>}
      </group>;
    })}
    {night && <>
      <points><bufferGeometry><bufferAttribute attach="attributes-position" args={[stars,3]} /></bufferGeometry><pointsMaterial color="#dce8ff" size={.12} sizeAttenuation fog={false} /></points>
      <mesh position={[-28,35,-35]}><sphereGeometry args={[1.7,16,12]} /><meshBasicMaterial color="#e7eddf" fog={false} /></mesh>
      {[villageHouses.find(h=>h.type==='koh-dach-2')!, villageHouses.find(h=>h.type==='rong-daol')!].map(({lamp:[x,y,z]},i) =>
        <pointLight key={i} position={[x,y,z]} color="#ffbb73" intensity={22} distance={11} decay={2} />)}
      <pointLight position={[WAT.hall[0],5,WAT.hall[2]+7.5]} color="#ffd18f" intensity={30} distance={13} decay={2} />
    </>}
  </group>;
}
