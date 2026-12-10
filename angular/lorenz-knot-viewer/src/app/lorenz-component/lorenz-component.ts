import { HeaderComponent } from '../header-component/header-component';
import { AfterViewInit, Component, ElementRef, inject, OnDestroy, ViewChild } from '@angular/core';

import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { DynamicalSystem } from '../service/dynamical-system';
import { BehaviorSubject, debounce, debounceTime, Subject, switchMap, tap } from 'rxjs';
import { LorenzTrajectoryResponse } from '../service/model/trajectory-response.model';
import { MatInput } from '@angular/material/input';
import { FormsModule } from '@angular/forms';
import { KnotInfoComponent } from '../knot-info-component/knot-info-component';
import { AsyncPipe } from '@angular/common';

@Component({
  imports: [MatInput, FormsModule, KnotInfoComponent, AsyncPipe],
  selector: 'app-lorenz-component',
  styleUrl: './lorenz-component.scss',
  templateUrl: './lorenz-component.html',
})
export class LorenzComponent {
  @ViewChild('rendererCanvas')
  canvasRef!: ElementRef<HTMLCanvasElement>;

  private scene!: THREE.Scene;
  private camera!: THREE.PerspectiveCamera;
  private renderer!: THREE.WebGLRenderer;
  private controls!: OrbitControls;

  private animationFrameId = 0;
  private resizeObserver!: ResizeObserver;

  private knotLine?: THREE.Line;
  private torusMesh?: THREE.Mesh;

  private readonly lorenzKnotSubject = new BehaviorSubject<number>(5);
  public lorenzKnot$ = this.lorenzKnotSubject.asObservable();

  private readonly dynamicalSystemService = inject(DynamicalSystem);
  public imageUrl = new Subject<string | null>();

  ngAfterViewInit(): void {
    this.initialiseScene();
    this.animate();
  }

  ngOnInit(): void {
    this.lorenzKnot$
      .pipe(
        debounceTime(1000),
        tap((period) => this.getLorenzKnot(period)),
      )
      .subscribe();

    this.dynamicalSystemService.knotDiagram$.pipe(tap()).subscribe();
  }

  public getLorenzKnot(period: number): void {
    this.dynamicalSystemService
      .getLorenzKnot(period) // You can change the number of returns as needed
      .pipe(
        debounceTime(1000),
        tap((data) => {
          this.drawLorenzKnot(data);
          this.dynamicalSystemService.updateKnotInfo(data);
        }),
        switchMap((data) =>
          this.dynamicalSystemService.getKnotDiagram(
            data.snappy_info.knot_name[0].__data__.identifier,
          ),
        ),
        tap((image) => (this.dynamicalSystemService.knotDiagram$.next(URL.createObjectURL(image)))),
      )
      .subscribe();
  }

  public updateLorenzKnot(event: InputEvent): void {
    const input = event.target as HTMLInputElement;
    const q = Number(input.value);
    this.lorenzKnotSubject.next(q);
  }

  private initialiseScene(): void {
    const canvas = this.canvasRef.nativeElement;

    // Scene
    this.scene = new THREE.Scene();
    this.scene.background = new THREE.Color(0x10131c);

    // Camera
    this.camera = new THREE.PerspectiveCamera(
      60,
      canvas.clientWidth / canvas.clientHeight,
      0.1,
      1000,
    );

    this.camera.position.set(0, 0, -30); // was (3,0,0) for torus

    // Renderer
    this.renderer = new THREE.WebGLRenderer({
      canvas,
      antialias: true,
    });

    this.renderer.setPixelRatio(window.devicePixelRatio);
    this.renderer.setSize(canvas.clientWidth, canvas.clientHeight);

    // Camera controls
    this.controls = new OrbitControls(this.camera, this.renderer.domElement);

    this.controls.enableDamping = true;

    // Lighting
    const ambientLight = new THREE.AmbientLight(0xffffff, 1.5);
    this.scene.add(ambientLight);

    const directionalLight = new THREE.DirectionalLight(0xffffff, 2);

    directionalLight.position.set(5, 10, 7);
    this.scene.add(directionalLight);

    // Resize handling
    this.resizeObserver = new ResizeObserver(() => {
      const width = canvas.clientWidth;
      const height = canvas.clientHeight;

      this.camera.aspect = width / height;
      this.camera.updateProjectionMatrix();

      this.renderer.setSize(width, height);
    });

    this.resizeObserver.observe(canvas);

    const geometry = new THREE.PlaneGeometry( 1, 1 );
    const material = new THREE.MeshBasicMaterial( { color: 0xffff00, side: THREE.DoubleSide } );
    const plane = new THREE.Mesh( geometry, material );
    //this.scene.add( plane );
  }

  private animate = (): void => {
    this.animationFrameId = requestAnimationFrame(this.animate);

    this.controls.update();
    this.renderer.render(this.scene, this.camera);
  };

  private drawLorenzKnot(data: LorenzTrajectoryResponse): void {
    console.log('Drawing Lorenz Knot with data:', data);
    const points = data.trajectory.map((point) => new THREE.Vector3(point[0], point[1], point[2]));

    const geometry = new THREE.BufferGeometry().setFromPoints(points);

    const material = new THREE.LineBasicMaterial({
      color: 0xff4444,
    });

    // Remove the previous trajectory if one exists.
    if (this.knotLine) {
      this.scene.remove(this.knotLine);
      this.knotLine.geometry.dispose();
      (this.knotLine.material as THREE.Material).dispose();
    }

    this.knotLine = new THREE.Line(geometry, material);
    this.scene.add(this.knotLine);

    if (this.torusMesh) {
      this.scene.remove(this.torusMesh);
      this.torusMesh.geometry.dispose();
      (this.torusMesh.material as THREE.Material).dispose();
    }
  }
}
