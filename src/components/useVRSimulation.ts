import {useEffect,useState} from 'react';
import type {createXRStore} from '@react-three/xr';
import {prepareLabSimulation} from '../labVRSimulation';
import {vrSimulationEnabled} from '../immersiveVR';

/** `?vr-sim=1` on the local development server only: a simulated Quest 3. */
export const vrSimulationOn=()=>vrSimulationEnabled(import.meta.env.DEV,window.location.hostname,window.location.search);

/** Gives the store the simulated headset when asked to. Returns why it failed. */
export function useVRSimulation(store:ReturnType<typeof createXRStore>,wanted=true):string {
  const [error,setError]=useState('');
  useEffect(()=>{
    if(!wanted||!vrSimulationOn())return;
    let cancelled=false;
    void prepareLabSimulation().then(device=>{if(device&&!cancelled)store.setState({emulator:device});})
      .catch(reason=>{if(!cancelled)setError(reason instanceof Error?reason.message:'Initialization failed');});
    return ()=>{cancelled=true;};
  },[store,wanted]);
  return error;
}
