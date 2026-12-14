import unittest

from transfer.sender import Sender
from transfer.receiver import Receiver


class TransferFlowTests(unittest.TestCase):
    def test_sender_and_receiver_round_trip_with_hash_verification(self):
        payload = b"hello jarvis transfer test"
        sender = Sender()
        packet = sender.send(payload)

        self.assertIn("sha256", packet)
        self.assertIn("chunks", packet)
        self.assertTrue(packet["chunks"] >= 1)

        receiver = Receiver()
        restored = receiver.receive(packet["payload"])
        self.assertEqual(restored, payload)
        self.assertTrue(receiver.verify(restored, packet["sha256"]))


if __name__ == "__main__":
    unittest.main()
