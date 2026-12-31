-- Example room 2
fn coMutfak = (
	coLayer "30_Mutfak"
	wy (OL_mutfakX - 12) OL_mutfakX OL_duvarK (OL_mutfakY + 12) 0 OL_zTavan "Mutfak_Duvar_Bati" M_duvar
	wx OL_mutfakX OL_xDogu OL_mutfakY (OL_mutfakY + 12) 0 OL_zTavan "Mutfak_Duvar_Kuzey" M_duvar
	bx OL_mutfakX OL_xDogu OL_tezY OL_mutfakY 0 OL_tezZ "Mutfak_Tezgah" M_tezgah
)