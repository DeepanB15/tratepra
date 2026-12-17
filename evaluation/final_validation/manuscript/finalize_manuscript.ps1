$ErrorActionPreference='Stop'; $p=(Resolve-Path 'evaluation/final_validation/manuscript/Tratepra_ICOECA_2027_Revised_Evidence_Based.docx').Path
$w=New-Object -ComObject Word.Application; $w.Visible=$false; $w.DisplayAlerts=0; $d=$w.Documents.Open($p,$false,$false)
for($i=$d.Paragraphs.Count;$i -ge 1;$i--){$r=$d.Paragraphs.Item($i).Range; $t=$r.Text; $v=$t.Trim(); $new=$null
if($v -like '*Published methods are compared at the literature level*'){$new='Published methods are compared at the literature level; no controlled replication was run. The previously reported Google Trends series is unverified because its original export is missing; it is not used as evidence or fused with the corpus.'}
elseif($v -like '*A stratified human review of 60 records is included*'){$new='The available 60-row annotation workbook has blank human-label fields; completed human review is not evidenced. A larger independently annotated gold-standard corpus, validated topic interpretability assessment, corpus-wide detection metrics, and controlled baseline comparisons remain necessary.'}
elseif($v -like '*A separate Google Trends export (India; 53 weekly observations*'){$new='No verified Google Trends export was available in this audit. No Trends observations are treated as experimental evidence or joined with the evaluated corpus. No Reddit community dataset was collected, and no subreddit was sampled; consequently, Reddit engagement and source-fusion performance were not measured.'}
elseif($v -like '*For the evidence reported here, the evaluated dashboard*'){$new='The verified experimental evidence uses Google News records. The previously described Google Trends export could not be located and is not treated as verified; no Reddit observations were collected. The study therefore does not estimate a fused Reddit/Google Trends signal, test cross-source lead–lag effects, or validate all six configured score signals simultaneously.'}
elseif($v -eq 'Descriptive Statistics of the Evaluated Run'){$new='Historical Dashboard Run Statistics (Unverified)'}
elseif($v -eq '316'+[char]13+[char]7 -or $v -eq '316'){$new='Not verified'}
elseif($v -eq '252'+[char]13+[char]7 -or $v -eq '252'){$new='Not verified'}
elseif($v -eq '64'+[char]13+[char]7 -or $v -eq '64'){$new='Not verified'}
elseif($v -eq '10'+[char]13+[char]7 -or $v -eq '10'){$new='Not verified'}
elseif($v -eq '3'+[char]13+[char]7 -or $v -eq '3'){$new='Not verified'}
elseif($v -eq '5'+[char]13+[char]7 -or $v -eq '5'){$new='Not verified'}
elseif($v -eq '1–10 December 2026'+[char]13+[char]7 -or $v -eq '1–10 December 2026'){$new='Not verified'}
elseif($v -eq 'Human review (n=60)'+[char]13+[char]7 -or $v -eq 'Human review (n=60)'){$new='Human screening (pending)'}
if($null -ne $new){$r.Text=$new+"`r"}
}
$d.Save();$d.Close();$w.Quit();'Updated remaining unverified table entries.'
