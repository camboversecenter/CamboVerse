import {describe,expect,it} from 'vitest';
import {Vector3} from 'three';
import {teleportLanding,teleportStick} from './vrTeleport';

const room:[number,number,number,number]=[-9,9,-8,11];
describe('teleport arc',()=>{
  it('lands on the floor ahead of a level controller',()=>{
    const {points,landing}=teleportLanding(new Vector3(0,1.2,2),new Vector3(0,0,-1),0,room);
    expect(landing!.y).toBe(0);expect(landing!.x).toBeCloseTo(0);expect(landing!.z).toBeLessThan(0);
    expect(points[0].toArray()).toEqual([0,1.2,2]);expect(points.at(-1)!.y).toBeCloseTo(0);
  });
  it('lands nearer when the controller points down',()=>{
    const from=new Vector3(0,1.2,2),level=teleportLanding(from,new Vector3(0,0,-1),0,room).landing!;
    const down=teleportLanding(from,new Vector3(0,-1,-1).normalize(),0,room).landing!;
    expect(from.z-down.z).toBeLessThan(from.z-level.z);
  });
  it('offers no landing outside the scene',()=>{
    expect(teleportLanding(new Vector3(0,1.2,-7.5),new Vector3(0,0,-1),0,room).landing).toBeUndefined();
  });
});
describe('teleport stick',()=>{
  it('aims while pushed forward and goes on release',()=>{
    expect(teleportStick(false,0,-.9)).toEqual({aiming:true,go:false});
    expect(teleportStick(true,0,-.5)).toEqual({aiming:true,go:false});
    expect(teleportStick(true,0,0)).toEqual({aiming:false,go:true});
  });
  it('ignores a sideways turn and a pull back',()=>{
    expect(teleportStick(false,.9,-.75)).toEqual({aiming:false,go:false});
    expect(teleportStick(false,0,.9)).toEqual({aiming:false,go:false});
  });
  it('cancels when the aiming stick is pulled back past centre',()=>{
    expect(teleportStick(true,0,.6)).toEqual({aiming:false,go:false});
  });
});
