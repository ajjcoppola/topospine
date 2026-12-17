// RISC-V RV32I instruction decoder + ALU / branch / memory control unit.
// Combinational control decode suitable for Yosys -> BLIF -> ABC horn_sop.
module cpu_rv32i_decoder (
    input  [31:0] instr,
    output reg [3:0] alu_op,
    output reg       alu_src,
    output reg       mem_read,
    output reg       mem_write,
    output reg       reg_write,
    output reg       branch,
    output reg       jump,
    output reg [1:0] wb_sel
);
    wire [6:0] opcode = instr[6:0];
    wire [2:0] funct3 = instr[14:12];
    wire [6:0] funct7 = instr[31:25];

    always @(*) begin
        alu_op    = 4'b0000;
        alu_src   = 1'b0;
        mem_read  = 1'b0;
        mem_write = 1'b0;
        reg_write = 1'b0;
        branch    = 1'b0;
        jump      = 1'b0;
        wb_sel    = 2'b00;

        case (opcode)
            7'b0110011: begin // R-type
                reg_write = 1'b1;
                case ({funct7[5], funct3})
                    4'b0000: alu_op = 4'b0000; // ADD
                    4'b1000: alu_op = 4'b0001; // SUB
                    4'b0111: alu_op = 4'b0010; // AND
                    4'b0110: alu_op = 4'b0011; // OR
                    4'b0100: alu_op = 4'b0100; // XOR
                    4'b0001: alu_op = 4'b0101; // SLL
                    4'b0101: alu_op = 4'b0110; // SRL
                    4'b1101: alu_op = 4'b0111; // SRA
                    4'b0010: alu_op = 4'b1000; // SLT
                    4'b0011: alu_op = 4'b1001; // SLTU
                    default: alu_op = 4'b0000;
                endcase
            end
            7'b0010011: begin // I-type ALU
                reg_write = 1'b1;
                alu_src   = 1'b1;
                case (funct3)
                    3'b000: alu_op = 4'b0000; // ADDI
                    3'b111: alu_op = 4'b0010; // ANDI
                    3'b110: alu_op = 4'b0011; // ORI
                    3'b100: alu_op = 4'b0100; // XORI
                    3'b001: alu_op = 4'b0101; // SLLI
                    3'b101: alu_op = funct7[5] ? 4'b0111 : 4'b0110;
                    3'b010: alu_op = 4'b1000; // SLTI
                    3'b011: alu_op = 4'b1001; // SLTIU
                    default: alu_op = 4'b0000;
                endcase
            end
            7'b0000011: begin // LOAD
                reg_write = 1'b1;
                alu_src   = 1'b1;
                mem_read  = 1'b1;
                wb_sel    = 2'b01;
                alu_op    = 4'b0000;
            end
            7'b0100011: begin // STORE
                alu_src   = 1'b1;
                mem_write = 1'b1;
                alu_op    = 4'b0000;
            end
            7'b1100011: begin // BRANCH
                branch = 1'b1;
                alu_op = (funct3 == 3'b000 || funct3 == 3'b001) ? 4'b0001 : 4'b1000;
            end
            7'b1101111: begin // JAL
                reg_write = 1'b1;
                jump      = 1'b1;
                wb_sel    = 2'b10;
            end
            7'b1100111: begin // JALR
                reg_write = 1'b1;
                alu_src   = 1'b1;
                jump      = 1'b1;
                wb_sel    = 2'b10;
                alu_op    = 4'b0000;
            end
            7'b0110111, 7'b0010111: begin // LUI / AUIPC
                reg_write = 1'b1;
                wb_sel    = 2'b11;
            end
            default: begin
            end
        endcase
    end
endmodule
