// This file is part of MiSTeward.
// SPDX-License-Identifier: GPL-3.0-or-later
// The generated service core between a model drive and MiSTer's hps_io. Prints its console. The drive is plugged in
// three times, the third time without a core.
`timescale 1ns/1ps
module tb #(parameter WIDE = 0);
    reg clk = 0, core_clk = 0, core = 1, rst = 1, plugged = 0;
    always #8 clk = ~clk;
    always #(WIDE ? 5.9 : 20.3) core_clk = ~core_clk & core;    // About 85 and 25 MHz, unrelated to 62.5
    wire         ready, req, in, done, rx_valid, rx_ready, tx_valid;
    wire [127:0] cdb;
    wire [4:0]   cdb_len;
    wire [31:0]  len, residue;
    wire [1:0]   status;
    wire [7:0]   rx_data, tx_data;
    wire         hps_wide, hps_wait, hps_strobe;
    wire [2:0]   hps_select;
    wire [15:0]  hps_din, hps_dout;

    misteward dut (
        .clk(clk), .rst(rst),
        .msc_ready(ready), .msc_req(req), .msc_cdb(cdb), .msc_cdb_len(cdb_len), .msc_in(in), .msc_len(len),
        .msc_done(done), .msc_status(status), .msc_residue(residue), .msc_rx_data(rx_data), .msc_rx_valid(rx_valid),
        .msc_rx_ready(rx_ready),
        .hps_clk(core_clk), .hps_wide(hps_wide), .hps_wait(hps_wait), .hps_din(hps_din), .hps_dout(hps_dout),
        .hps_strobe(hps_strobe), .hps_select(hps_select),
        .console_tx_data(tx_data), .console_tx_valid(tx_valid), .console_tx_ready(1'b1),
        .console_rx_data(8'd0), .console_rx_valid(1'b0), .console_rx_ready());
    drive_model drive (
        .clk(clk), .plugged(plugged),
        .msc_ready(ready), .msc_req(req), .msc_cdb(cdb), .msc_cdb_len(cdb_len), .msc_in(in), .msc_len(len),
        .msc_done(done), .msc_status(status), .msc_residue(residue), .msc_rx_data(rx_data), .msc_rx_valid(rx_valid),
        .msc_rx_ready(rx_ready));
    core_model #(.WIDE(WIDE)) core_model (
        .clk_sys(core_clk), .hps_wide(hps_wide), .hps_wait(hps_wait), .hps_din(hps_din), .hps_dout(hps_dout),
        .hps_strobe(hps_strobe), .hps_select(hps_select));

    integer ends = 0;
    reg [79:0] last = 0;
    always @(posedge clk) if (tx_valid && !rst) begin
        $write("%c", tx_data); $fflush;
        last = {last[71:0], tx_data};
        if (last == "CORE READY" || last == "iSTer core") ends = ends + 1;
    end
    initial begin
        #200 rst = 0;
        #200000 plugged = 1;
        wait (ends == 1); #100000 plugged = 0;
        #200000 plugged = 1;
        wait (ends == 2); #100000 plugged = 0; core = 0;
        #200000 plugged = 1;
        wait (ends == 3); #20000 $display("\nSIMULATION TIME %0d ms", $time/1000000); $finish;
    end
    initial begin #(64'd10000000000) $display("\nTIMEOUT"); $finish; end
endmodule
