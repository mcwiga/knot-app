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

export interface LorenzTrajectoryResponse {
  number_of_returns: number;
  trajectory: number[][];
  crossing_states: number[][];
  snappy_info: SnappyInfo;
}

interface SnappyInfo {
  hyperbolic_volume: number;
  determinant: number;
  knot_name: SnappyKnotData[];
}

interface SnappyKnotData {
  __data__: {
    alexander: string;
    determinant: number;
    hyperbolic_volume: number | string;
    identifier: string;
    min_crossings: number;
  };
}
export interface KnotNumbers {
  p: number;
  q: number;
}
