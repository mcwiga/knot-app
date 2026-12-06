import { ComponentFixture, TestBed } from '@angular/core/testing';
import { LorenzComponent } from './lorenz-component';

describe('LorenzComponent', () => {
  let component: LorenzComponent;
  let fixture: ComponentFixture<LorenzComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [LorenzComponent],
    }).compileComponents();

    fixture = TestBed.createComponent(LorenzComponent);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
