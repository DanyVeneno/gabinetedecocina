import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const canvas = document.querySelector('#cabinet-canvas');
const fallback = document.querySelector('#viewer-fallback');
const prefersReduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const gsap = window.gsap;
const ScrollTrigger = window.ScrollTrigger;
if (gsap && ScrollTrigger) gsap.registerPlugin(ScrollTrigger);

let scene, camera, renderer, controls, cabinet;
const parts = {};
let currentMode = 'assembled';
let doorsOpen = false;
const partInfo = {
  top: {number:'01', name:'Cubierta inoxidable', description:'Acero inoxidable AISI 304 de 1.2 mm sobre dos bases de triplay de 18 mm. Salpicadero posterior de 50 mm.', anchor:[.30,.88,.18], page:5},
  frame: {number:'02', name:'Bastidor de pino', description:'Cuatro patas de 70 × 70 mm y largueros, travesaños y refuerzos de 70 × 40 mm. Las secciones se verifican tras el cepillado.', anchor:[-.685,.60,.245], page:6},
  shelves: {number:'03', name:'Repisas de triplay', description:'Dos repisas de triplay de 18 mm, cada una de 1300 × 420 mm, apoyadas en el bastidor.', anchor:[.15,.484,.18], page:5},
  sides: {number:'04', name:'Paneles laterales', description:'Dos paneles de triplay de 15 mm, de 780 × 420 mm, colocados entre los postes.', anchor:[.728,.58,.10], page:5},
  leftDoor: {number:'05', name:'Puertas correderas', description:'Dos blancos orientativos de triplay de 15 mm, de 665 × 530 mm. El corte final depende del riel y del vano instalados.', anchor:[-.32,.46,.31], page:5},
  tracks: {number:'06', name:'Rieles dobles', description:'Perfiles superior e inferior de 1300 mm, con guías y topes. Confirmar la ficha del herraje antes de mecanizar las puertas.', anchor:[.48,.75,.31], page:7},
  feet: {number:'07', name:'Niveladores', description:'Cuatro niveladores regulables de 40 mm nominales permiten ajustar el mueble antes del anclaje al muro.', anchor:[-.685,.02,.245], page:7}
};

function selectPart(key) {
  const info = partInfo[key];
  document.querySelector('#part-name').textContent = `${info.number} / ${info.name}`;
  document.querySelector('#part-description').textContent = info.description;
  document.querySelector('#part-cut-link').href = `assets/Gabinete_cocina_V6_plano_profesional.pdf#page=${info.page}`;
  document.querySelectorAll('.part-hotspot').forEach(button => {
    const active = button.dataset.part === key;
    button.classList.toggle('active', active);
    button.setAttribute('aria-pressed', String(active));
  });
}

function updateHotspots() {
  const panel = document.querySelector('.viewer-panel');
  const width = panel.clientWidth;
  const height = panel.clientHeight;
  for (const button of document.querySelectorAll('.part-hotspot')) {
    const part = parts[button.dataset.part];
    if (!part || !part.visible) {
      button.hidden = true;
      continue;
    }
    const point = part.localToWorld(new THREE.Vector3(...partInfo[button.dataset.part].anchor));
    point.project(camera);
    const x = (point.x + 1) * width / 2;
    const y = (1 - point.y) * height / 2;
    button.hidden = point.z < -1 || point.z > 1 || x < 20 || x > width - 20 || y < 40 || y > height - 40;
    button.style.left = `${x}px`;
    button.style.top = `${y}px`;
  }
}

function box(parent, w, h, d, x, y, z, material, bevel = false) {
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), material);
  mesh.position.set(x, y, z);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  parent.add(mesh);
  return mesh;
}
function group(name) {
  const g = new THREE.Group();
  g.name = name;
  cabinet.add(g);
  parts[name] = g;
  return g;
}
function buildCabinet() {
  cabinet = new THREE.Group();
  scene.add(cabinet);
  const wood = new THREE.MeshStandardMaterial({ color: 0x202321, roughness: .72, metalness: 0 });
  const woodEdge = new THREE.MeshStandardMaterial({ color: 0x4d4132, roughness: .84 });
  const ply = new THREE.MeshStandardMaterial({ color: 0x303431, roughness: .75 });
  const steel = new THREE.MeshStandardMaterial({ color: 0xbac8c7, metalness: .82, roughness: .24 });
  const rail = new THREE.MeshStandardMaterial({ color: 0x849390, metalness: .66, roughness: .32 });
  const footMat = new THREE.MeshStandardMaterial({ color: 0x171d1c, metalness: .55, roughness: .4 });

  const frame = group('frame');
  for (const x of [-.685, .685]) for (const z of [-.245, .245]) {
    box(frame,.07,.78,.07,x,.43,z,wood);
    box(frame,.055,.015,.055,x,.04,z,woodEdge);
  }
  for (const y of [.155,.44,.785]) {
    for (const z of [-.245,.245]) box(frame,1.3,.07,.04,0,y,z,wood);
    for (const x of [-.685,.685]) box(frame,.04,.07,.42,x,y,0,wood);
  }
  for (const y of [.155,.44]) box(frame,1.3,.07,.04,0,y,0,wood);
  box(frame,.04,.07,.42,0,.785,0,wood);

  const shelves = group('shelves');
  for (const y of [.199,.484]) {
    box(shelves,1.3,.018,.42,0,y,0,ply);
    box(shelves,1.3,.004,.42,0,y-.012,0,woodEdge);
  }
  const sides = group('sides');
  for (const x of [-.728,.728]) box(sides,.015,.78,.42,x,.43,0,ply);
  const back = group('back');
  box(back,1.3,.78,.009,0,.43,-.285,ply);

  const top = group('top');
  box(top,1.48,.018,.6,0,.838,0,ply);
  box(top,1.48,.012,.6,0,.853,0,steel);
  box(top,1.48,.05,.008,0,.877,-.297,steel);
  box(top,1.48,.028,.005,0,.831,.299,steel);
  for (const x of [-.738,.738]) box(top,.005,.028,.6,x,.831,0,steel);

  const tracks = group('tracks');
  for (const y of [.215,.747]) for (const z of [.289,.306]) box(tracks,1.3,.008,.009,0,y,z,rail);

  const leftDoor = group('leftDoor');
  box(leftDoor,.665,.53,.015,-.3175,.48,.291,ply);
  box(leftDoor,.665,.004,.015,-.3175,.213,.291,woodEdge);
  const rightDoor = group('rightDoor');
  box(rightDoor,.665,.53,.015,.3175,.48,.308,ply);
  box(rightDoor,.665,.004,.015,.3175,.213,.308,woodEdge);
  const pullGeom = new THREE.CylinderGeometry(.018,.018,.003,24);
  for (const [door,x,z] of [[leftDoor,-.045,.302],[rightDoor,.045,.319]]) {
    const pull = new THREE.Mesh(pullGeom,rail);
    pull.rotation.x=Math.PI/2;
    pull.position.set(x,.48,z);
    door.add(pull);
  }

  const feet = group('feet');
  for (const x of [-.685,.685]) for (const z of [-.245,.245]) {
    box(feet,.04,.04,.04,x,.02,z,footMat);
    box(feet,.048,.007,.048,x,.004,z,footMat);
  }
}

function tween(target, props) {
  if (gsap && !prefersReduced) gsap.to(target,{...props,duration:.9,ease:'power3.inOut'});
  else Object.assign(target,props);
}
function setMode(mode) {
  currentMode=mode;
  const exploded=mode==='exploded';
  const frameOnly=mode==='frame';
  for (const key of ['sides','back','top','tracks','leftDoor','rightDoor']) parts[key].visible=!frameOnly;
  parts.shelves.visible=true;
  parts.feet.visible=true;
  const offsets={top:[0,exploded ? .30 : 0,0],sides:[exploded ? -.10 : 0,0,0],back:[0,0,exploded ? -.18 : 0],tracks:[0,exploded ? .10 : 0,exploded ? .15 : 0],feet:[0,exploded ? -.10 : 0,0]};
  for (const [key,[x,y,z]] of Object.entries(offsets)) {
    tween(parts[key].position,{x,y,z});
  }
  tween(parts.shelves.position,{y:exploded ? .045 : 0});
  tween(parts.leftDoor.position,{x:exploded ? (doorsOpen ? .45 : -.12) : (doorsOpen ? .60 : 0),z:exploded ? .24 : 0});
  tween(parts.rightDoor.position,{x:exploded ? .12 : 0,z:exploded ? .32 : 0});
  document.querySelectorAll('.mode-button').forEach(button=>{
    const active=button.dataset.mode===mode;
    button.classList.toggle('active',active);
    button.setAttribute('aria-pressed',String(active));
  });
  document.querySelector('#doors-button').disabled=frameOnly;
}
function toggleDoors() {
  doorsOpen=!doorsOpen;
  setMode(currentMode);
  const button=document.querySelector('#doors-button');
  button.setAttribute('aria-pressed',String(doorsOpen));
  button.firstChild.textContent=doorsOpen?'Cerrar puertas ':'Abrir puertas ';
}

try {
  scene=new THREE.Scene();
  camera=new THREE.PerspectiveCamera(36,1,.1,100);
  camera.position.set(2.45,1.75,2.85);
  renderer=new THREE.WebGLRenderer({canvas,antialias:true,alpha:true,powerPreference:'high-performance'});
  renderer.setPixelRatio(Math.min(devicePixelRatio,2));
  renderer.shadowMap.enabled=true;
  renderer.shadowMap.type=THREE.PCFShadowMap;
  renderer.toneMapping=THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure=1.45;
  scene.add(new THREE.AmbientLight(0xc5e0dd,1.5));
  const key=new THREE.DirectionalLight(0xfff0d7,3.2);key.position.set(3,5,4);key.castShadow=true;key.shadow.mapSize.set(1024,1024);key.shadow.camera.left=-3;key.shadow.camera.right=3;key.shadow.camera.top=3;key.shadow.camera.bottom=-3;scene.add(key);
  const fill=new THREE.DirectionalLight(0xb9dfd6,1.8);fill.position.set(-3,2,-3);scene.add(fill);
  const ground=new THREE.Mesh(new THREE.PlaneGeometry(5,5),new THREE.ShadowMaterial({opacity:.24}));ground.rotation.x=-Math.PI/2;ground.position.y=-.012;ground.receiveShadow=true;scene.add(ground);
  buildCabinet();
  controls=new OrbitControls(camera,canvas);
  controls.target.set(0,.45,0);
  controls.enableDamping=true;
  controls.dampingFactor=.06;
  controls.minDistance=2.1;
  controls.maxDistance=6;
  controls.maxPolarAngle=Math.PI/2.05;
  controls.update();
  const resize=()=>{const width=canvas.clientWidth,height=canvas.clientHeight;camera.aspect=width/height;camera.updateProjectionMatrix();renderer.setSize(width,height,false)};
  new ResizeObserver(resize).observe(canvas);
  resize();
  renderer.setAnimationLoop(()=>{controls.update();updateHotspots();renderer.render(scene,camera)});
  document.querySelectorAll('.mode-button').forEach(button=>button.addEventListener('click',()=>setMode(button.dataset.mode)));
  document.querySelectorAll('.part-hotspot').forEach(button=>button.addEventListener('click',()=>selectPart(button.dataset.part)));
  selectPart('top');
  document.querySelector('#doors-button').addEventListener('click',toggleDoors);
  if (gsap && ScrollTrigger && !prefersReduced) {
    gsap.fromTo(cabinet.rotation,{y:-.25},{y:.2,ease:'none',scrollTrigger:{trigger:'#explorar',start:'top bottom',end:'bottom top',scrub:1}});
  }
} catch(error) {
  console.error('No se pudo iniciar el modelo 3D',error);
  fallback.hidden=false;
}

if(gsap && ScrollTrigger && !prefersReduced){
  gsap.from('.hero .reveal',{autoAlpha:0,y:32,duration:.85,stagger:.11,ease:'power2.out',delay:.15});
  gsap.utils.toArray('.section-head').forEach(el=>gsap.from(el,{autoAlpha:0,y:45,duration:.8,scrollTrigger:{trigger:el,start:'top 85%',once:true}}));
  gsap.from('.material-card',{autoAlpha:0,y:60,stagger:.12,duration:.8,scrollTrigger:{trigger:'.material-grid',start:'top 82%',once:true}});
  gsap.utils.toArray('.timeline-step').forEach(el=>gsap.from(el,{autoAlpha:0,x:50,duration:.7,scrollTrigger:{trigger:el,start:'top 85%',once:true}}));
  gsap.from('.finish-copy',{autoAlpha:0,x:-45,duration:.8,scrollTrigger:{trigger:'.finish-section',start:'top 75%',once:true}});
  gsap.from('.finish-visual',{autoAlpha:0,x:45,duration:.8,scrollTrigger:{trigger:'.finish-section',start:'top 75%',once:true}});
}
const menuButton=document.querySelector('.menu-toggle');
menuButton.addEventListener('click',()=>{const open=document.querySelector('.nav-links').classList.toggle('open');menuButton.setAttribute('aria-expanded',String(open));menuButton.setAttribute('aria-label',open?'Cerrar menú':'Abrir menú')});
document.querySelectorAll('.nav-links a').forEach(a=>a.addEventListener('click',()=>{document.querySelector('.nav-links').classList.remove('open');menuButton.setAttribute('aria-expanded','false')}));
