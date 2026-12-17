// TPU systolic MXU weight-stationary tile next-state / output control (combinational).
// Encodes the same FSM transitions as a sequential controller for Yosys->ABC cec.
module tpu_systolic_ctrl (
    input  [2:0] state,
    input        start,
    input        weight_ready,
    input        act_ready,
    input        acc_done,
    input  [7:0] acc_raw,
    input  [7:0] scale,
    input        buf_sel_in,
    output reg [2:0] next_state,
    output reg       load_weights,
    output reg       stream_acts,
    output reg       accumulate,
    output reg       writeback,
    output reg       buf_sel_out,
    output reg [7:0] acc_quant
);
    localparam S_IDLE  = 3'd0;
    localparam S_LOADW = 3'd1;
    localparam S_STREAM= 3'd2;
    localparam S_ACC   = 3'd3;
    localparam S_QUANT = 3'd4;
    localparam S_WB    = 3'd5;

    reg [15:0] scaled;

    always @(*) begin
        scaled = acc_raw * scale;
        if (scaled > 16'd255)
            acc_quant = 8'd255;
        else
            acc_quant = scaled[7:0];

        next_state   = state;
        load_weights = 1'b0;
        stream_acts  = 1'b0;
        accumulate   = 1'b0;
        writeback    = 1'b0;
        buf_sel_out  = buf_sel_in;

        case (state)
            S_IDLE: begin
                if (start)
                    next_state = S_LOADW;
            end
            S_LOADW: begin
                load_weights = 1'b1;
                if (weight_ready)
                    next_state = S_STREAM;
            end
            S_STREAM: begin
                stream_acts = 1'b1;
                if (act_ready)
                    next_state = S_ACC;
            end
            S_ACC: begin
                accumulate = 1'b1;
                if (acc_done)
                    next_state = S_QUANT;
            end
            S_QUANT: begin
                next_state = S_WB;
            end
            S_WB: begin
                writeback   = 1'b1;
                buf_sel_out = ~buf_sel_in;
                next_state  = S_IDLE;
            end
            default: next_state = S_IDLE;
        endcase
    end
endmodule
