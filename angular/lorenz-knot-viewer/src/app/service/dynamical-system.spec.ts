import { TestBed } from '@angular/core/testing';
import { DynamicalSystem } from './dynamical-system';

describe('DynamicalSystem', () => {
  let service: DynamicalSystem;

  beforeEach(() => {
    TestBed.configureTestingModule({});
    service = TestBed.inject(DynamicalSystem);
  });

  it('should be created', () => {
    expect(service).toBeTruthy();
  });
});
