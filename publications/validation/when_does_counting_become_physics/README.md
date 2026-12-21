# Forward check for "Arithmon: When Does Counting Become Physics?"

`Arithmon_forward_check.py` reproduces the electroweak calculations of Appendices B.0 and B.3 of the essay *Arithmon: When Does Counting Become Physics?* (B. de La Fournière, December 2026; [10.5281/zenodo.25492802](https://doi.org/10.5281/zenodo.25492802), [PhilArchive](https://philpapers.org/rec/DELAWD-3)).

It needs Python 3 and the standard library only.

```
python3 Arithmon_forward_check.py
```

The script prints the numbers quoted in the essay and asserts them:

- the W and Z masses implied by the dictionary entries for M_H²/(2v_F²), M_H/M_W and M_W/M_Z, and their distance from the 2026 reference masses (−15.8 and −52.0 quoted mass uncertainties);
- the forward estimates of the W mass and of the squared weak sine, with the proposed value 3/13 withheld, through the fit of Awramik, Czakon, Freitas and Weiglein (Phys. Rev. D 69, 053006) and through transported MS-bar corrections;
- the control with external inputs, using the formula of Degrassi, Gambino and Giardino (JHEP 05 (2015) 154).

The low-Z runs extrapolate the mass fit outside the region where its authors checked it. The essay says what each number does and does not establish.

The dictionary these entries come from is version 3.6 of *The K₇ Dictionary* ([10.5281/zenodo.24584099](https://doi.org/10.5281/zenodo.24584099)); its own validation material is in [`../v3.6/`](../v3.6/).
