import heapq
import os
import json
import struct
import argparse
import math
from typing import Dict, Optional, Tuple, List

class BinaryTree:
    def __init__(self, value: Optional[str], freq: int):
        self.value = value
        self.freq = freq
        self.left: Optional[BinaryTree] = None
        self.right: Optional[BinaryTree] = None

    def __lt__(self, other):
        return self.freq < other.freq

    def __eq__(self, other):
        return self.freq == other.freq

class HuffmanCoding:
    def __init__(self, verbose: bool = False):
        self.heap = []
        self.codes: Dict[str, str] = {}
        self.reverse_mapping: Dict[str, str] = {}
        self.verbose = verbose

    def _make_frequency_dict(self, text: str) -> Dict[str, int]:
        frequency = {}
        for character in text:
            frequency[character] = frequency.get(character, 0) + 1
        return frequency

    def _make_heap(self, frequency: Dict[str, int]):
        for key in frequency:
            node = BinaryTree(key, frequency[key])
            heapq.heappush(self.heap, node)

    def _merge_nodes(self):
        while len(self.heap) > 1:
            node1 = heapq.heappop(self.heap)
            node2 = heapq.heappop(self.heap)

            merged = BinaryTree(None, node1.freq + node2.freq)
            merged.left = node1
            merged.right = node2

            heapq.heappush(self.heap, merged)

    def _make_codes_helper(self, root: BinaryTree, current_code: str):
        if root is None:
            return

        if root.value is not None:
            self.codes[root.value] = current_code
            self.reverse_mapping[current_code] = root.value
            return

        self._make_codes_helper(root.left, current_code + "0")
        self._make_codes_helper(root.right, current_code + "1")

    def _make_codes(self):
        root = heapq.heappop(self.heap)
        self._make_codes_helper(root, "")
        self.heap = [root] 

    def _get_encoded_text(self, text: str) -> str:
        encoded_chars = []
        for char in text:
            encoded_chars.append(self.codes[char])
        return "".join(encoded_chars)

    def _pad_encoded_text(self, encoded_text: str) -> str:
        extra_padding = 8 - len(encoded_text) % 8
        for i in range(extra_padding):
            encoded_text += "0"
        
        padded_info = "{0:08b}".format(extra_padding)
        encoded_text = padded_info + encoded_text
        return encoded_text

    def _get_byte_array(self, padded_encoded_text: str) -> bytearray:
        if len(padded_encoded_text) % 8 != 0:
            print("Padding error")
            exit(0)

        b = bytearray()
        for i in range(0, len(padded_encoded_text), 8):
            byte = padded_encoded_text[i:i+8]
            b.append(int(byte, 2))
        return b

    def _calculate_entropy(self, frequency: Dict[str, int], total_chars: int) -> float:
        entropy = 0
        for char, count in frequency.items():
            probability = count / total_chars
            if probability > 0:
                entropy += probability * math.log2(probability)
        return -entropy

    def compress(self, path: str) -> str:
        filename, _ = os.path.splitext(path)
        output_path = filename + ".bin"

        with open(path, 'r') as file:
            text = file.read().rstrip()

        frequency = self._make_frequency_dict(text)
        self._make_heap(frequency)
        self._merge_nodes()
        self._make_codes()

        encoded_text = self._get_encoded_text(text)
        padded_encoded_text = self._pad_encoded_text(encoded_text)
        b = self._get_byte_array(padded_encoded_text)
        
        header_data = json.dumps(frequency).encode('utf-8')
        header_length = len(header_data)
        
        header_struct = struct.pack('I', header_length)

        with open(output_path, 'wb') as output:
            output.write(header_struct)
            output.write(header_data)
            output.write(bytes(b))

        if self.verbose:
            original_size = os.path.getsize(path)
            compressed_size = os.path.getsize(output_path)
            total_chars = len(text)
            entropy = self._calculate_entropy(frequency, total_chars)
            theoretical_min_bits = entropy * total_chars
            theoretical_min_bytes = theoretical_min_bits / 8

            print(f"\n--- Compression Statistics ---")
            print(f"Original Size:    {original_size} bytes")
            print(f"Compressed Size:  {compressed_size} bytes")
            print(f"Compression Ratio: {compressed_size / original_size * 100:.2f}% (Space used)")
            print(f"Shannon Entropy:   {entropy:.4f} bits/symbol")
            print(f"Theoretical Limit: {theoretical_min_bytes:.2f} bytes (Minimum possible size)")
            
            efficiency = theoretical_min_bytes / compressed_size * 100
            print(f"Efficiency vs Limit: {efficiency:.2f}%")
            print("------------------------------\n")

        print(f"Compressed to: {output_path}")
        return output_path

    def decompress(self, input_path: str) -> str:
        filename, _ = os.path.splitext(input_path)
        output_path = filename + "_decompressed.txt"

        with open(input_path, 'rb') as file:
            header_length_data = file.read(4)
            header_length = struct.unpack('I', header_length_data)[0]
            
            header_data = file.read(header_length)
            frequency = json.loads(header_data.decode('utf-8'))
            
            self.heap = []
            self.codes = {}
            self.reverse_mapping = {}
            self._make_heap(frequency)
            self._merge_nodes()
            self._make_codes()
            
            bit_string = ""
            byte = file.read(1)
            while(len(byte) > 0):
                byte = ord(byte)
                bits = bin(byte)[2:].rjust(8, '0')
                bit_string += bits
                byte = file.read(1)

            padded_info = bit_string[:8]
            extra_padding = int(padded_info, 2)
            bit_string = bit_string[8:] 
            encoded_text = bit_string[:-1*extra_padding]

            current_code = ""
            decoded_text = []
            
            for bit in encoded_text:
                current_code += bit
                if current_code in self.reverse_mapping:
                    character = self.reverse_mapping[current_code]
                    decoded_text.append(character)
                    current_code = ""
            
            with open(output_path, 'w') as output:
                output.write("".join(decoded_text))
            
            print(f"Decompressed to: {output_path}")
            return output_path

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Huffman Coding Compression Tool")
    parser.add_argument("action", choices=["compress", "decompress"], help="Action to perform")
    parser.add_argument("file", help="Path to the file")
    parser.add_argument("-v", "--verbose", action="store_true", help="Show compression statistics and entropy analysis")
    
    args = parser.parse_args()
    
    h = HuffmanCoding(verbose=args.verbose)
    
    if args.action == "compress":
        h.compress(args.file)
    elif args.action == "decompress":
        h.decompress(args.file)