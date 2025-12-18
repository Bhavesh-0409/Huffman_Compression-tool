Huffman Coding Compression Tool

A professional, robust implementation of the Huffman Coding algorithm in Python. This tool provides lossless file compression with O(N) runtime complexity for encoding and includes advanced features like binary header serialization and Shannon Entropy analysis.

Features

Efficient Encoding: Optimized buffering using lists to ensure O(N) linear time complexity (avoiding the O(N^2) string concatenation anti-pattern).

Self-Contained Archives: Implements a custom binary file format with serialized JSON headers, allowing files to be decompressed without external frequency maps.

Information Theory Analysis: Includes a verbose mode to calculate Shannon Entropy and compare compression efficiency against the theoretical mathematical limit.

CLI Interface: Fully functional Command Line Interface with argparse.

Type Safety: Comprehensive Python type hinting for maintainability.

Usage

Compress a File

To compress a file and see the entropy statistics:

python huffman_pro.py compress big_file.txt --verbose


Output:

  Compression Statistics
Original Size:    1048 bytes
Compressed Size:  620 bytes
Compression Ratio: 59.16%
Shannon Entropy:   4.1205 bits/symbol
Theoretical Limit: 540.20 bytes
Efficiency vs Limit: 87.13%


Decompress a File

python huffman_pro.py decompress big_file.bin


Technical Details

Complexity

Time: O(N log K) where N is file size and K is unique characters.

Space: O(K) to store the Huffman tree.

Requirements

Python 3.6+

No external libraries required (Standard Library only).
