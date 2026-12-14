# Methods and Evaluation

## Start with a Staged Baseline

1. **Rule baseline:** contact/stability or direction/persistence rule using validated available signals.
2. **Modular predictor:** classify a defined state such as stable grasp/readiness using causal temporal features from tactile and robot state.
3. **Policy gate:** convert scores to hold/wait/release; require safety conditions independently from the model.
4. **Sensor ablations:** compare tactile modalities separately and together only if streams and trial counts allow fair comparison.
5. **Advanced policy:** end-to-end Transformer or diffusion policy is a stretch option, not the default starting method.

## Candidate Comparisons

- Rule-based baseline versus learned predictor.
- Tactile-only versus robot-state-only versus combined, if data supports it.
- Wrist-F/T-only, GelSight-only, and fused input (plus proprioception), if the streams are synchronized.
- Modular state prediction versus end-to-end policy only if there are enough demonstrations and a safe evaluation route.

Select a small number of comparisons with Vignesh. Do not try every architecture in the literature.

## Evaluation Split

- Split by whole trial at minimum because overlapping windows from one trial are strongly related.
- Hold out participants for claims about unseen people; hold out objects/sessions if making those generalization claims.
- Tune features and thresholds on training/validation data only; evaluate final choices on held-out data.

## Metrics

- Premature/false release rate and counts on hold-expected trials.
- Successful handover rate with numerator and denominator.
- Release delay after the agreed readiness reference and timing tolerance.
- Delayed-release rate or time-to-release.
- Precision/recall/F1 as supporting classification metrics, not the sole result.
- Failure types, interventions, missing data, and uncertainty.

A strong thesis may conclude that a sensor/model helps only in some conditions or does not beat the baseline. The value is a fair, reproducible experiment and careful interpretation.
