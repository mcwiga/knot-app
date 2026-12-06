import { Component, signal } from '@angular/core';
import { KnotComponent } from './knot-component/knot-component';
import { HeaderComponent } from './header-component/header-component';
import { RouterOutlet } from '@angular/router';

@Component({
  imports: [KnotComponent, HeaderComponent, RouterOutlet],
  selector: 'app-root',
  styleUrl: './app.scss',
  templateUrl: './app.html',
  template: `<h1>Lorenz Knot Visualiser</h1>
    <app-knot-viewer />`
})
export class App {
  protected readonly title = signal('lorenz-knot-viewer');
}
