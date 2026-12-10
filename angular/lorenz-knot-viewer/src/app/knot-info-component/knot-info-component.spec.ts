import { ComponentFixture, TestBed } from '@angular/core/testing';
import { KnotInfoComponent } from './knot-info-component';

describe('KnotInfoComponent', () => {
  let component: KnotInfoComponent;
  let fixture: ComponentFixture<KnotInfoComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [KnotInfoComponent],
    }).compileComponents();

    fixture = TestBed.createComponent(KnotInfoComponent);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
