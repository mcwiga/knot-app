import { Component, inject } from '@angular/core';
import { DynamicalSystem } from '../service/dynamical-system';
import { BehaviorSubject, tap } from 'rxjs';
import { AsyncPipe, NgForOf } from '@angular/common';

@Component({
  imports: [AsyncPipe, NgForOf],
  selector: 'app-knot-info-component',
  styleUrl: './knot-info-component.scss',
  templateUrl: './knot-info-component.html',
})
export class KnotInfoComponent {
  public dynamicalSystemService = inject(DynamicalSystem);
  public currentKnotName = new BehaviorSubject<string>('');

  ngOnInit(): void {
    this.dynamicalSystemService.currentKnotData$
      .pipe(tap((knotName) => this.currentKnotName.next(knotName)))
      .subscribe(() => console.log('Current Knot Name:', this.currentKnotName));
  }
}
