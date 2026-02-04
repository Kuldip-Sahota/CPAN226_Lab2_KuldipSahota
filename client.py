# This program was modified by [Kuldip Sahota] / [N01695125]

import socket
import argparse
import time
import os

def run_client(target_ip, target_port, input_file):
    # 1. Create a UDP socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server_address = (target_ip, target_port)

    print(f"[*] Sending file '{input_file}' to {target_ip}:{target_port}")

    if not os.path.exists(input_file):
        print(f"[!] Error: File '{input_file}' not found.")
        return

    try:
        with open(input_file, 'rb') as f:
            seq_num = 0  # Sequence number for Stop-and-Wait
            while True:
                # Read a chunk of the file
                chunk = f.read(1024) # Smaller packet size
                if not chunk:
                    break

                # Prepare packet with sequence number
                packet = seq_num.to_bytes(4, 'big') + chunk

                while True:
                    # Send the chunk
                    sock.sendto(packet, server_address)

                    # Wait for ACK with timeout
                    sock.settimeout(0.5)  # 0.5 seconds
                    try:
                        ack, _ = sock.recvfrom(4)
                        ack_num = int.from_bytes(ack, 'big')
                        if ack_num == seq_num:
                            break  # ACK received, go to next packet
                        else:
                            print(f"[!] Received wrong ACK {ack_num}, resending packet {seq_num}")
                    except socket.timeout:
                        print(f"[!] Timeout waiting for ACK {seq_num}, resending")
                        continue

                seq_num += 1
                time.sleep(0.001)  # Optional: prevent buffer overflow

        # Send empty packet to signal "End of File"
        sock.sendto(b'', server_address)
        print("[*] File transmission complete.")

    except Exception as e:
        print(f"[!] Error: {e}")
    finally:
        sock.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Naive UDP File Sender")
    parser.add_argument("--target_ip", type=str, default="127.0.0.1", help="Destination IP (Relay or Server)")
    parser.add_argument("--target_port", type=int, default=12000, help="Destination Port")
    parser.add_argument("--file", type=str, required=True, help="Path to file to send")
    args = parser.parse_args()

    run_client(args.target_ip, args.target_port, args.file)
