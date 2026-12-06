import { HttpClient } from '@angular/common/http';
import { inject, Service } from '@angular/core';
import {
  BehaviorSubject,
  debounce,
  debounceTime,
  distinctUntilChanged,
  filter,
  map,
  Observable,
} from 'rxjs';
import { KnotNumbers, TrajectoryResponse } from './model/trajectory-response.model';

@Service()
export class DynamicalSystem {
  private url = 'http://127.0.0.1:8000/api/trajectory';
  private knotNumbers: KnotNumbers = {
    p: 3,
    q: 5,
  };
  private readonly torusKnotData = new BehaviorSubject<KnotNumbers>(this.knotNumbers);
  public torusKnotData$ = this.torusKnotData
    .asObservable();

  httpService = inject(HttpClient);

  getTorusKnot(p: number, q: number): Observable<TrajectoryResponse> {
    const reqBody = {
      p: p,
      q: q,
    };
    console.log('Making Request');
    return this.httpService.post<TrajectoryResponse>(this.url, reqBody);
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
