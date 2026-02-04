# This program was modified by [Kuldip Sahota] / [N01695125]

import socket
import argparse

def run_server(port, output_file):
    # 1. Create a UDP socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    # 2. Bind the socket to the port (0.0.0.0 means all interfaces)
    server_address = ('', port)
    print(f"[*] Server listening on port {port}")
    print(f"[*] Server will save each received file as 'received_<ip>_<port>.jpg' based on sender.")
    sock.bind(server_address)

    # 3. Keep listening for new transfers
    try:
        while True:
            f = None
            sender_filename = None
            expected_seq = 0  # Track next expected sequence number
            buffer = {}       # Store out-of-order packets
            while True:
                data, addr = sock.recvfrom(1024 + 4)  # 4 extra bytes for sequence number
                # Protocol: If we receive an empty packet, it means "End of File"
                if not data:
                    print(f"[*] End of file signal received from {addr}. Closing.")
                    break
                if f is None:
                    print("==== Start of reception ====")
                    ip, sender_port = addr
                    sender_filename = f"received_{ip.replace('.', '_')}_{sender_port}.jpg"
                    f = open(sender_filename, 'wb')
                    print(f"[*] First packet received from {addr}. File opened for writing as '{sender_filename}'.")

                # Extract sequence number
                seq_num = int.from_bytes(data[:4], 'big')
                payload = data[4:]

                # Buffer and reorder logic
                if seq_num == expected_seq:
                    f.write(payload)
                    expected_seq += 1
                    # Check buffer for next sequences
                    while expected_seq in buffer:
                        f.write(buffer.pop(expected_seq))
                        expected_seq += 1
                elif seq_num > expected_seq:
                    # Packet arrived early, store in buffer
                    buffer[seq_num] = payload
                    print(f"[!] Out-of-order packet {seq_num} (expected {expected_seq}) buffered.")
                else:
                    # Duplicate or old packet
                    print(f"[!] Duplicate/old packet {seq_num} ignored.")

                # Send ACK for received sequence
                sock.sendto(seq_num.to_bytes(4, 'big'), addr)

            if f:
                f.close()
            print("==== End of reception ====")
    except KeyboardInterrupt:
        print("\n[!] Server stopped manually.")
    except Exception as e:
        print(f"[!] Error: {e}")
    finally:
        sock.close()
        print("[*] Server socket closed.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Naive UDP File Receiver")
    parser.add_argument("--port", type=int, default=12001, help="Port to listen on")
    parser.add_argument("--output", type=str, default="received_file.jpg", help="File path to save data")
    args = parser.parse_args()

    try:
        run_server(args.port, args.output)
    except KeyboardInterrupt:
        print("\n[!] Server stopped manually.")
    except Exception as e:
        print(f"[!] Error: {e}")
