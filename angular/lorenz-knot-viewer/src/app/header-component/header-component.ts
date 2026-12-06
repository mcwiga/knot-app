import { Component, inject } from '@angular/core';
import { MatFormField, MatInput} from '@angular/material/input';
import {FormsModule} from '@angular/forms';
import { DynamicalSystem } from '../service/dynamical-system';
import { AsyncPipe } from '@angular/common';



@Component({
  imports: [ FormsModule, MatInput, AsyncPipe ],
  selector: 'app-header-component',
  styleUrl: './header-component.scss',
  templateUrl: './header-component.html',
})
export class HeaderComponent {

  dynamicsService = inject(DynamicalSystem)

  updatePValue(event: InputEvent): void {
    const p = Number(event.data)
    if (p) {
      this.dynamicsService.updateKnotNumberP(p)
    }
  }

  updateQValue(event: InputEvent): void {
    const input = event.target as HTMLInputElement;
    const q = Number(input.value);

    if (q) {
      this.dynamicsService.updateKnotNumberQ(q)
    }
  }
}
