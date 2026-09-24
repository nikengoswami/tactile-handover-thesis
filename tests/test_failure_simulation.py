from __future__ import annotations

import unittest

import numpy as np

from src.tactile_handover.failure_simulation import FailureScenario, ScenarioSimulator


class FailureSimulationTests(unittest.TestCase):
    def test_simulator_generates_requested_scenarios(self) -> None:
        simulator = ScenarioSimulator(sequence_length=40, seed=42)
        trials = simulator.generate_batch([FailureScenario.READY, FailureScenario.SLIP])

        self.assertEqual(len(trials), 2)
        self.assertEqual(trials[0].scenario, FailureScenario.READY.value)
        self.assertEqual(trials[1].scenario, FailureScenario.SLIP.value)
        self.assertEqual(trials[0].sequence.shape, (40,))
        self.assertTrue(np.all(trials[0].sequence >= 0.0))

    def test_slip_scenario_has_late_contact_drop(self) -> None:
        simulator = ScenarioSimulator(sequence_length=40, seed=7)
        trial = simulator.generate(FailureScenario.SLIP)

        early = float(np.mean(trial.sequence[:15]))
        late = float(np.mean(trial.sequence[-10:]))
        self.assertGreater(early, late)


if __name__ == "__main__":
    unittest.main()
