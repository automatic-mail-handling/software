class ArduinoControl:
    # https://youtu.be/hdcTmpvDO0I
    @staticmethod
    def i_like_to_move_it_move_it(connection, compartment):
        connection.clear_input_buffer()

        connection.write(f"{compartment}\n".encode())
        if not connection.wait_for_header(
            b"READY",
        ):
            raise RuntimeError("Arduino never replied READY")
        print("Arduino is ready again")
