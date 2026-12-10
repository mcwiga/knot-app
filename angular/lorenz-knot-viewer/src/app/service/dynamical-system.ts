import { HttpClient } from '@angular/common/http';
import { inject, Service } from '@angular/core';
import {
  BehaviorSubject,
  map,
  Observable,
  Subject,
} from 'rxjs';
import { KnotNumbers, TrajectoryResponse, LorenzTrajectoryResponse} from './model/trajectory-response.model';

@Service()
export class DynamicalSystem {
  private torusKnotUrl = 'http://127.0.0.1:8000/api/trajectory';
  private lorenzKnotUrl = 'http://127.0.0.1:8000/api/lorenz';
  private getKnotDiagramUrl = 'http://127.0.0.1:8000/api/get-knot-diagram';
  private knotNumbers: KnotNumbers = {
    p: 3,
    q: 5,
  };

  public listOfProperties = [
    { name: "Hyperbolic Volume : ", value: ""},
    { name: "Crossing Number : ", value: ""},
    { name: "Knot Determinant : ", value: "" },
    { name: "Alexander Polynomial : ", value: "" },
  ];
  private DEFAULT_RETURN_NUMBER = 8

  private readonly torusKnotData = new BehaviorSubject<KnotNumbers>(this.knotNumbers);
  public torusKnotData$ = this.torusKnotData
    .asObservable();

  
  private readonly currentKnotData  = new BehaviorSubject<string>("No knot loaded");
  public currentKnotData$ = this.currentKnotData
    .asObservable();

  private readonly lorenzKnotData = new BehaviorSubject<number>(this.DEFAULT_RETURN_NUMBER);
  public lorenzKnotData$ = this.lorenzKnotData
    .asObservable();

  public knotDiagram$ = new Subject<string | null>();

  httpService = inject(HttpClient);

  getTorusKnot(p: number, q: number): Observable<TrajectoryResponse> {
    const reqBody = {
      p: p,
      q: q,
    };
    return this.httpService.post<TrajectoryResponse>(this.torusKnotUrl, reqBody);
  }

  getKnotDiagram(knotName: string): Observable<Blob> {
    console.log(knotName)
    if (knotName.at(0) === "K") {
      knotName = knotName.slice(1).replace("n", "n_");
    }
    const reqBody = {
      name: knotName,
    };
    return this.httpService.post<Blob>(this.getKnotDiagramUrl, reqBody, { responseType: 'blob' });
  }

  getLorenzKnot(number_of_returns: number): Observable<LorenzTrajectoryResponse> {
    const reqBody = {
      number_of_returns: number_of_returns,
    };
    return this.httpService.post<LorenzTrajectoryResponse>(this.lorenzKnotUrl, reqBody);
  }

  updateKnotInfo(data: LorenzTrajectoryResponse): void {
    const snappyData = data.snappy_info.knot_name[0].__data__
    const knotName = `The Lorenz Knot is ${snappyData.identifier}`;
    console.log(data.snappy_info.knot_name)
    this.listOfProperties[0].value = snappyData.hyperbolic_volume?.toString();
    this.listOfProperties[1].value = snappyData.min_crossings?.toString();
    this.listOfProperties[2].value = snappyData.determinant?.toString();
    this.listOfProperties[3].value = snappyData?.alexander;
    this.currentKnotData.next(knotName);
  }

  updateKnotNumberP(p: number): void {
    const knotNumbers: KnotNumbers = { p: p, q: this.torusKnotData.value.q };
    console.log('TADA: p  val', p);
    this.torusKnotData.next(knotNumbers);
  }

  updateKnotNumberQ(q: number): void {
    const knotNumbers: KnotNumbers = { p: this.torusKnotData.value.p, q: q };
    this.torusKnotData.next(knotNumbers);
  }

  getKnotNumberP(): Observable<number> {
    return this.torusKnotData$.pipe(map((item) => item.p));
  }

  getKnotNumberQ(): Observable<number> {
    return this.torusKnotData$.pipe(map((item) => item.q));
  }
}
