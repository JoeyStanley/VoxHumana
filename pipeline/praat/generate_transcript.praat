form: "Generate transcript"
	sentence: "Job directory", "."
	word: "Speaker name", "WY001"
endform

only_tier = 1
tg = Read from file: "'job_directory$'/whisper_output/'speaker_name$'.TextGrid"

output_file$ = "'job_directory$'/whisper_output/'speaker_name$'_lines.txt"
writeFile: output_file$, ""

n_intervals = Get number of intervals: only_tier
for i from 1 to n_intervals

	@show_start_time

	text$ = Get label of interval: only_tier, i
	appendFileLine: output_file$, "'start_time$''tab$''text$'"

endfor

Remove

procedure show_start_time

	# Round down to a whole second before splitting into minutes and seconds,
	# so 9.7 is 0:09 and 59.6 is 0:59 (not 0:010 and 0:60).
	start_time = Get start time of interval: only_tier, i
	start_time = floor(start_time)

	# Get the minutes
	min$ = string$(start_time div 60)

	# Get the seconds
	sec = start_time mod 60
	sec$ = string$(sec)
	if sec < 10
		sec$ = "0'sec$'"
	endif

	# Get the display version
	start_time$ = "'min$':'sec$'"

endproc
