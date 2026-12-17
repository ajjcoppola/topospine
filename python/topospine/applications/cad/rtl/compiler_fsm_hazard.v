// 5-stage pipeline hazard / forwarding + peephole fusion (pure combinational).
module compiler_fsm_hazard (
    input  [4:0] rs1_d,
    input  [4:0] rs2_d,
    input  [4:0] rd_x,
    input  [4:0] rd_m,
    input        reg_write_x,
    input        reg_write_m,
    input        mem_read_x,
    input        is_branch_d,
    input        is_load_d,
    input        is_store_d,
    input        is_alu_d,
    input  [2:0] pipe_state,
    output reg       stall_if,
    output reg       stall_id,
    output reg       flush_id,
    output reg [1:0] fwd_a,
    output reg [1:0] fwd_b,
    output reg       fuse_load_alu,
    output reg [2:0] next_pipe_state
);
    localparam P_RUN   = 3'd0;
    localparam P_STALL = 3'd1;
    localparam P_FLUSH = 3'd2;

    wire load_use = mem_read_x && reg_write_x &&
                    (rd_x != 5'd0) &&
                    ((rd_x == rs1_d) || (rd_x == rs2_d));

    always @(*) begin
        fwd_a = 2'b00;
        fwd_b = 2'b00;
        if (reg_write_m && (rd_m != 5'd0) && (rd_m == rs1_d))
            fwd_a = 2'b10;
        if (reg_write_m && (rd_m != 5'd0) && (rd_m == rs2_d))
            fwd_b = 2'b10;
        if (reg_write_x && (rd_x != 5'd0) && (rd_x == rs1_d))
            fwd_a = 2'b01;
        if (reg_write_x && (rd_x != 5'd0) && (rd_x == rs2_d))
            fwd_b = 2'b01;

        stall_if = load_use;
        stall_id = load_use;
        flush_id = is_branch_d && !load_use;
        fuse_load_alu = is_load_d && is_alu_d && !is_store_d && !load_use;

        if (load_use)
            next_pipe_state = P_STALL;
        else if (is_branch_d)
            next_pipe_state = P_FLUSH;
        else
            next_pipe_state = P_RUN;

        // Keep unused input referenced for synthesis stability
        if (pipe_state == P_FLUSH && !is_branch_d && !load_use)
            next_pipe_state = P_RUN;
    end
endmodule
