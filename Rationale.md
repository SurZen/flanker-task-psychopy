# Flanker Task (Modified Eriksen) — Scientific Rationale
### Mind After Midnight Study | Sleep and Health Research Program
### Department of Psychiatry, University of Arizona

---

## Overview

This document describes the scientific rationale, theoretical background, and
psychophysiological significance of the Modified Eriksen Flanker Task as implemented
for the Mind After Midnight (MaM) study. For installation and technical documentation,
see README.md.

---

## The Mind After Midnight Study

The Mind After Midnight study is a clinical research investigation examining how
nocturnal wakefulness — being awake between approximately 1am and 4am — affects
cognitive control, emotional processing, and suicide risk. The study administered
a comprehensive neuropsychological battery at multiple timepoints across the
circadian cycle (morning at 9am, evening at 9pm, and overnight at 3am) to
characterize how performance on cognitive and affective tasks fluctuates with
time of day in individuals with varying histories of suicidal ideation.

The Flanker Task was the primary psychophysiological probe of executive function
in the MaM battery, administered with continuous EEG recording.

---

## What the Flanker Task Measures

The Eriksen Flanker Task is a well-validated and widely-used measure of cognitive
control, response inhibition, and selective attention. Participants respond to a
center target letter while suppressing interference from flanking distractor letters.

### The Core Manipulation: Congruency

- **Congruent trials** — Flankers match the target (e.g., MMMMM, NNNNN)
  → Flankers facilitate the correct response
- **Incongruent trials** — Flankers differ from the target (e.g., NNMNN, MMNMM)
  → Flankers compete with the correct response, generating response conflict

The **congruency effect** — slower reaction times and lower accuracy on incongruent
versus congruent trials — is the primary behavioral index of interference resolution
and cognitive control efficiency.

### MaM Modification: Letter Sets

The MaM version uses different letter-set pairs across blocks (MN, FE, QO, VU, TI)
to guard against practice effects across repeated same-day administrations. This
modification is critical for a circadian study design where participants complete
the battery at morning, evening, and overnight timepoints. Standard arrow-based
flanker tasks are susceptible to learning effects that confound time-of-day
comparisons.

### Task Parameters

- 10 blocks × 40 trials = 400 trials total
- 50% congruent, 50% incongruent trials per block
- Congruency runs constrained to prevent more than 3 consecutive same-congruency
  trials (controlled via pseudorandom shuffling algorithm)
- Mid-task break after block 6
- Total time on task approximately 15 minutes

---

## Psychophysiological Targets

The Flanker Task was selected as an EEG probe because it reliably elicits three
well-characterized neurophysiological signals, each reflecting distinct aspects of
prefrontal-ACC function:

### Frontal Midline Theta (FMT)

FMT refers to theta band oscillations (3–8 Hz) measured at midline fronto-central
electrodes (Fz, FCz, Cz).

**Theoretical significance:** FMT is most prominent during cognitive exertion and
fatigue, correlating positively with working memory load and sustained attention
demands. Multiple source localization studies have identified the anterior cingulate
cortex (ACC) — specifically the dorsal ACC (dACC) — as the primary generator of
FMT. Importantly, FMT correlates negatively with default mode network (DMN) activity
during rest, indexing engagement of task-positive networks.

**MaM prediction:** FMT was hypothesized to be highest during overnight testing
(3am), consistent with prior characterizations of circadian rhythms in theta power
density and interpreted as a proxy for dACC exhaustion under conditions of
nocturnal wakefulness.

Primary measurement electrodes:

| Electrode | Location | Role |
|-----------|----------|------|
| Fz | Midline frontal | Most commonly used FMT site |
| FCz | Frontocentral | Strong theta during cognitive tasks |
| Cz | Central midline | Validates midline distribution |

### Error-Related Negativity (ERN)

The ERN is a response-locked ERP component — a sharp negative deflection peaking
approximately 50–150 ms following an erroneous response — maximal at frontal-central
midline leads (FCz).

**Theoretical significance:** Multiple ERP and source localization studies have
localized ERN generation to the ACC, with fMRI convergence placing this signal in
the rostral ACC (rACC). The ERN has been conceptualized as an affective signal
related to threat monitoring — self-generated errors prompt a cascade of
physiological changes mirroring the body's response to perceived danger. This
interpretation is supported by the robust finding that ERN amplitude is significantly
larger in individuals with anxiety disorders and depression, reflecting heightened
self-monitoring and sensitivity to internally-generated threat.

**MaM prediction:** ERN amplitude was predicted to be larger during overnight
testing (3am) relative to morning and evening, representing a proxy measure of
failures to deactivate the rACC and DMN during cognitively demanding task execution
under nocturnal circadian conditions.

Primary measurement electrodes:

| Electrode | Location | Role |
|-----------|----------|------|
| FCz | Frontocentral | Peak amplitude site for ERN |
| Fz | Frontal midline | Distribution tracking |
| Cz | Central midline | Spatial topography confirmation |

### Theta Phase Synchronization: ACC–Lateral Prefrontal Coupling

Beyond amplitude measures, the MaM Flanker protocol examined the degree of theta
oscillation synchronization between the dACC and lateral prefrontal cortex.

**Theoretical significance:** An accumulating body of evidence indicates that theta
band coherence in the task-positive network (TPN) binds the dACC and lateral
prefrontal cortex into a functional network supporting sustained cognitive control.
Synchronization between these regions is quantified by extracting oscillatory phase
and power from current-source-density transformed EEG data, providing a direct
index of prefrontal-cingulate coupling strength.

**MaM prediction:** Although subjects were hypothesized to show higher FMT at 3am
(reflecting greater dACC activation), this was predicted to come at the expense of
functional coupling with the lateral prefrontal cortex — reduced at 3am relative to
morning and evening. The coupling strength between ACC and lateral prefrontal cortex
was expected to correlate directly with Flanker behavioral performance.

---

## Relevance to Nocturnal Suicidality

The Flanker Task was selected for the MaM battery because executive function deficits
are a well-documented feature of suicidal behavior:

**Cognitive control and suicidal crises** — Impaired executive function reduces the
capacity to generate and evaluate alternative solutions during acute distress,
narrowing the behavioral repertoire in ways that may increase suicide risk.

**Nocturnal exacerbation** — Circadian disruption and sleep deprivation are
independently associated with both cognitive control failures and elevated suicide
risk. The MaM study specifically tested whether these effects converge at 3am.

**ACC dysfunction** — The ACC is central to both cognitive control (via ERN and
FMT) and the affective processing implicated in suicidal thinking. The Flanker
provides a direct assay of ACC function that is sensitive to circadian variation.

**Behavioral prediction** — The primary behavioral hypothesis was that participants
would demonstrate worse Flanker performance at overnight testing (3am) relative to
morning (9am) and evening (9pm), as benchmarked by reaction time and percentage
correct responses.

---

## Role in the Broader Battery

The Flanker Task was positioned as a bridge between the resting EEG assessment
(which established baseline FMT) and the Emotional Anticipation Task (which
extended the EEG recording into affective processing). This sequencing allowed:

1. **Baseline characterization** of dACC oscillatory state via resting FMT
2. **Task-evoked characterization** via ERN and theta-phase coupling during
   cognitive control demands
3. **Affective characterization** via the subsequent EAT — probing whether the
   same ACC networks showed different patterns during emotional anticipation

Together these three EEG windows provided a multi-faceted portrait of prefrontal-
cingulate function across the circadian cycle.

---

## Key References

Eriksen, B. A., & Eriksen, C. W. (1974). Effects of noise letters upon the
identification of a target letter in a nonsearch task. *Perception &
Psychophysics*, 16(1), 143–149.

Gehring, W. J., Goss, B., Coles, M. G., Meyer, D. E., & Donchin, E. (1993).
A neural system for error detection and compensation. *Psychological Science*,
4(6), 385–390.

Hsieh, L. T., & Ranganath, C. (2014). Frontal midline theta oscillations during
working memory encoding and maintenance. *NeuroImage*, 85, 721–729.

Cavanagh, J. F., & Frank, M. J. (2014). Frontal theta as a mechanism for
cognitive control. *Trends in Cognitive Sciences*, 18(8), 414–421.

Van Veen, V., & Carter, C. S. (2002). The anterior cingulate as a conflict
monitor: fMRI and ERP studies. *Physiology & Behavior*, 77(4–5), 477–482.

Bernstein, E. E., Curtiss, J. E., Wu, G. W., Barreira, P. J., & McNally, R. J.
(2019). Impaired cognitive control and suicidality. *Depression and Anxiety*,
36(5), 441–450.

---

## Citation

If you use or adapt this task in your research, please cite the Mind After Midnight
study and this repository:

Sangpo, S. (2025). *Flanker Task (Modified Eriksen) — Mind After Midnight Study*
[Software]. Sleep and Health Research Program, Department of Psychiatry,
University of Arizona. https://github.com/SurZen/flanker-task-psychopy
