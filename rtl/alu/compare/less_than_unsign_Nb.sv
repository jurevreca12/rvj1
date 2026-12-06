// Copyright 2026, Jožef Stefan Institute and University of Ljubljana, Slovenia
// Apache 2.0 License, see LICENSE file in root directory
// SPDX-License-Identifier: Apache-2.0
//

module less_than_unsign_Nb #(parameter int N = 32) (
  input  logic [N-1:0] a,
  input  logic [N-1:0] b,
  output logic [N-1:0] r
);
  logic lt;
  assign lt = a < b;
  assign r = { {N-1{1'b0}}, lt};
endmodule
