export interface TrajectoryResponse {
  p: number;
  q: number;
  trajectory: number[][];
  torus: {
    major_radius: number;
    minor_radius: number;
  };
  closure_error: number;
}

export interface KnotNumbers {
  p: number;
  q: number;
}