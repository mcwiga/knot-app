import { ComponentFixture, TestBed } from '@angular/core/testing';
import { KnotComponent } from './knot-component';

describe('KnotComponent', () => {
  let component: KnotComponent;
  let fixture: ComponentFixture<KnotComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [KnotComponent],
    }).compileComponents();

    fixture = TestBed.createComponent(KnotComponent);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
