// 8-warp SIMT GPU scheduler: ready/mask arbiter + shared-memory bank conflict hint.
module gpu_warp_arbiter (
    input  [7:0] warp_ready,
    input  [7:0] warp_pred_mask0,
    input  [7:0] warp_pred_mask1,
    input  [7:0] warp_pred_mask2,
    input  [7:0] warp_pred_mask3,
    input  [7:0] warp_pred_mask4,
    input  [7:0] warp_pred_mask5,
    input  [7:0] warp_pred_mask6,
    input  [7:0] warp_pred_mask7,
    input  [2:0] last_grant,
    input  [7:0] bank_busy,
    output reg [2:0] grant_id,
    output reg [7:0] grant_mask,
    output reg       grant_valid,
    output reg       bank_conflict
);
    integer i;
    reg [7:0] cand;
    reg [7:0] masks [0:7];
    reg found;

    always @(*) begin
        masks[0] = warp_pred_mask0;
        masks[1] = warp_pred_mask1;
        masks[2] = warp_pred_mask2;
        masks[3] = warp_pred_mask3;
        masks[4] = warp_pred_mask4;
        masks[5] = warp_pred_mask5;
        masks[6] = warp_pred_mask6;
        masks[7] = warp_pred_mask7;

        cand = warp_ready;
        // Suppress warps whose active lanes collide with busy shared-memory banks
        for (i = 0; i < 8; i = i + 1) begin
            if ((masks[i] & bank_busy) != 8'b0)
                cand[i] = 1'b0;
        end

        grant_id    = 3'd0;
        grant_mask  = 8'd0;
        grant_valid = 1'b0;
        bank_conflict = (warp_ready != cand) && (warp_ready != 8'd0);
        found = 1'b0;

        // Round-robin from last_grant+1
        for (i = 1; i <= 8; i = i + 1) begin
            if (!found) begin
                if (cand[(last_grant + i[2:0]) & 3'd7]) begin
                    grant_id    = (last_grant + i[2:0]) & 3'd7;
                    grant_mask  = masks[grant_id];
                    grant_valid = 1'b1;
                    found       = 1'b1;
                end
            end
        end
    end
endmodule
