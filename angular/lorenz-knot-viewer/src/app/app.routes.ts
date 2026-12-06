import { Routes } from '@angular/router';
import { App } from './app';
import { KnotComponent } from './knot-component/knot-component';
import { LorenzComponent } from './lorenz-component/lorenz-component';

export const routes: Routes = [
    {
    path: '',
    component: KnotComponent
  },
  {
    path: 'lorenz',
    component: LorenzComponent
  }
];
