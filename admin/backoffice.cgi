#!/usr/bin/perl

# BACKOFFICE - TRIADS

use cPanelUserConfig;
use utf8;
use CGI;
use JSON;
use Data::Dumper;
use DBI;

# binmode STDIN, "utf8";
binmode STDOUT, "utf8";

my $KKdb     = "dbi:Pg:dbname=gametrix_triads";
my $KKdbuser = "gametrix";
my $KKdbpass = "MentoMeter";

my $dbh = &dblogin();
my $par = CGI->new; 

my $tid	   = $par->param('tid');
my $w1     = $par->param('word1');
my $w2     = $par->param('word2');
my $w3     = $par->param('word3');
my $common = $par->param('common');


sub dblogin {
    $dbh = DBI->connect($KKdb, $KKdbuser, $KKdbpass) || die "dblogin har problemer: $DBI::errstr";
    return $dbh;
}


my $tabell = $par->param('tabell') || "triads";
my $error = "";


if ($tabell eq "delete") {
	$dbh->do(qq!delete from triads where tid = $tid!);
	$tabell = "triads";
	$tid    = "";
	}

if ($tabell eq "addRow") {
	
	# Update
	if ($tid && $w1 && $w2 && $w3 && $common) {
		$sth = $dbh->prepare(qq!update triads set words = array[?, ?, ?], common = ? where tid = $tid!);
#		$sth = $dbh->prepare(qq!update triads set common = ? where tid = $tid!);
#		warn qq!update triads set words = array[?, ?, ?], common = ? where tid = ?, $w1, $w2, $w3, $common, $tid!;
		$sth->execute($w1, $w2, $w3, $common) || die "Cant update: $DBI::errstr";
		$w1 = $w2 = $w3 = $common = "";
		}
	# New triad
	elsif ($w1 && $w2 && $w3 && $common) {
		$sth = $dbh->prepare(qq!insert into triads (words, common) values (array[?, ?, ?], ?)!);
		$sth->execute($w1, $w2, $w3, $common);
		$w1 = $w2 = $w3 = $common = "";
		}
	# Somethings missing
	else { 
		$error = qq!Please fill out all words and the common term (got $w1, $w2, $w3, $common)!;
		}
	$tabell = "triads";
	$tid    = "";
	}

elsif ($tabell eq "edit") {
	($w1, $w2, $w3, $common) = $dbh->selectrow_array(qq!select words[1], words[2], words[3], common from triads where tid = $tid!);
	$tabell = "triads";
	}

my $triads = qq!"triads": [
{ "col": "tid", "navn": "#", "type": "id", "key": 1 },
{ "col": "difficulty", "name": "diff.", "type": "toggle","vals": ["1",  "2", "3"]}, 
{ "col": "word1", "navn": "W1", "type": "varchar", "redigerbar": 1, "column": "words1" }, 
{ "col": "word2", "navn": "W2", "type": "varchar", "redigerbar": 1, "column": "words2" }, 
{ "col": "word3", "navn": "W3", "type": "varchar", "redigerbar": 1, "column": "words3" }, 
{ "col": "common", "navn": "Commonality", "type": "varchar", "redigerbar": 1 }, 
{ "col": "solved" ,  "type": "integer" }, 
{ "col": "used",  "type" : "integer" }, 
{ "col": "by",  "type": "varchar" },
{ "col": "tid", "navn": "edit", "type": "edit" },
{ "col": "tid", "navn": "delete", "type": "delete" }
]
!;

my $users = qq!"users": [
{ "col": "uid", "navn": "#", "type": "id", "key": 1 },
{ "col": "username", "name": "Username", "type": "text" }, 
{ "col": "registered", "navn": "Registered", "type": "date" }, 
{ "col": "lastlogin", "navn": "Last login" } 
]
!;

my $plays = qq!"plays": [
{ "col": "pid", "navn": "#", "type": "id", "key": 1 },
{ "col": "usr", "name": "user #", "type": "text" }, 
{ "col": "date", "navn": "date", "type": "date" }, 
{ "col": "score", "navn": "score" } 
]
!;


# { "col": "edit", "navn": "edit", "type": "link", "href": "?tabell=edit&tid=[tid]" },
# { "col": "delete", "navn": "delete", "type": "delete", "href": "?tabell=delete&tid=[tid]" }


$tabeller = qq!{ $triads, $users, $plays}!;


$rt = $rt{$tabell} || $tabell;


print qq!Content-type: text/html\n\n!;

$tabeller = decode_json($tabeller);

@alletabeller = keys(%{$tabeller});

my $felter = join(', ', map { $_->{col} } @{$tabeller->{$tabell}});
my @kolonner   = map { $_->{col} } @{$tabeller->{$tabell}}; # Kanskje introdusere "navn"?
my @redigerbar = map { $_->{redigerbar} } @{$tabeller->{$tabell}}; # Kanskje introdusere "navn"?
my @typer      = map { $_->{type} } @{$tabeller->{$tabell}}; # Kanskje introdusere "navn"?
my @summer     = map { $_->{summer} } @{$tabeller->{$tabell}}; # Kolonner som skal summeres i denne tabellen

$antkolonner = int(scalar(@{$tabeller->{$tabell}}));

for($i=0; $i <= $antkolonner; $i++) {
	
	if ($i > 200) { exit; }
	
	if ($tabeller->{$tabell}[$i]->{key} eq "1") {
		
		$settings->{$tabell}{keyname} = $tabeller->{$tabell}[$i]->{col};
		$settings->{$tabell}->{keycol} = $i;
		}
	
	$orden->{$tabell}{$tabeller->{$tabell}[$i]->{col}} = $i;
	}

my $meny = qq!<a href="?tabell=users">Users</a> | <a href="?tabell=triads">Triads</a> | <a href="?tabell=plays">Games</a>!;



print qq!<html><head>
<title>Triads</title>
<link rel="stylesheet" href="admin.css" type="text/css">
<script src="js/jquery-2.2.4.min.js"></script>
<script src="js/jquery.dataTables.min.js"></script>
<link rel="stylesheet" type="text/css" href="css/jquery.dataTables.css">
<style>
/* blink */
.blink {
  animation: blinker 1s step-start infinite;
  font-size: 70px;
  font-weight: bold;
  color: red;
  text-decoration: underline;
}
/*
\@keyframes blinker {
  50% {
    opacity: 0;
  }
}
*/

input[type=radio] {
	width: 1rem;
	height: 1rem;
	}

/* Editvindu */
#editwindow, #velgevindu {
  background: #fff;
  background: -moz-linear-gradient(top, #dedede 0%, #ffffff 100%);
  background: -webkit-linear-gradient(top, #dedede 0%, #ffffff 100%);
  background: -webkit-gradient(linear, left top, left bottom, color-stop(0, #dedede), color-stop(1, #ffffff));
  background: -o-linear-gradient(top, #dedede 0%, #ffffff 100%);
  background: -ms-linear-gradient(top, #dedede 0%, #ffffff 100%);
  background: linear-gradient(top, #dedede 0%, #ffffff 100%);
  margin: 0 auto;
  width: 310px;
  padding: 10px 5px 10px 5px;
  text-align: center;
  position: absolute;
  box-shadow: rgba(0, 0, 0, 0.3) 2px 2px 2px ;
  border-radius: 10px;
  display: none;
  z-index: 999;
}

#editwindow:after, #velgevindu:after {
  content: "";
  position: absolute;
  box-shadow: rgba(0, 0, 0, 0.3) 2px 2px 2px ;
  -moz-transform: rotate(45deg);
  -webkit-transform: rotate(45deg);
  bottom: -10px;
  left: 50px;
  border-width: 10px;
  border-style: solid;
  border-color: transparent #FFF #FFF transparent;
  z-index: 998;
}

#velgevindu .verdi {
	display: block;
	background-color: rgba(255,255,255,.7);
	margin-top: 4px;
	margin-bottom: 4px;
	padding: 4px;
	width: 80%;
	margin-left: 10%;
	text-align: left;
	}

#editfelt {
	width: 220px;
	min-width: 220px;
	background-color: transparent;
	font-size: 1em;
	border: 0;
	border-color: transparent;
	margin-left: 2em;
	}
#editfelt:focus {
	outline: none;
	}
#lukkefelt {
	width: 1.5em;
	height: 1.5em;
	line-height: 1.5em;
	border-radius: 1em;
	background-color: red;
	color: #ffffff;
	font-weight: bold;
	position: absolute;
	left: .5em;
	top: .5em;
	font-family: "Arial";
	}
#submitfelt {
	width: 1.5em;
	height: 1.5em;
	line-height: 1.5em;
	border-radius: 1em;
	background-color: green;
	color: #ffffff;
	font-weight: bold;
	position: absolute;
	right: .5em;
	top: .5em;
	}
#submitfelt.aktivert {
	background-color: red;
	}

IMG.pw {
	max-width: 100;
	max-height: 100;
	width: auto;
	height: auto;
	}

TD.img {
	border-bottom: 2px dotted red;
	}

INPUT[type=file].handler {
	visibility: hidden; 
	height: 1px;
	position: absolute;
	font-size: 10px;
}

TD.status1, TD.aktiv1, TD.st1 {
	background: radial-gradient(circle at center, #1e931c 0%,#1e931c 12px,#ffffff 13px); /* W3C, IE10+, FF16+, Chrome26+, Opera12+, Safari7+ */
	color: transparent;
	}
TD.status0, TD.aktiv0, TD.st0 {
	background: radial-gradient(circle at center, #db2b2b 0%,#db2b2b 12px,#ffffff 13px); /* W3C, IE10+, FF16+, Chrome26+, Opera12+, Safari7+ */
	color: transparent;
	}



</style>
<script>
var i18n = JSON.parse('{ "previousMonth" : "Forrige Måned", "nextMonth": "Neste Måned", "months": ["Januar","Februar","Mars","April","Mai","Juni","Juli","August","September","Oktober","November","Desember"], "weekdays": ["Søndag","Mandag","Tirsdag","Onsdag","Torsdag","Fredag","Lørdag"], "weekdaysShort": ["Søn","Man","Tir","Ons","Tor","Fre","Lør"] }');
var tabell;
var aktivCelle;

\$(document).ready( function () {

	\$('#tabellvelger').val('$tabell');

	// DataTables, bare hvis vi har tabellinnhold
	var tbl = \$("#tabell");
	if (tbl.find('td').length) {
		tabell = \$('#tabell').DataTable({"pageLength": 15, "order": [[ 0, 'asc' ], [ 1, 'asc' ]]});
		}
	
	\$("#velgevindu #lukkefelt").click(function() { \$("#velgevindu").hide();})
	\$("#velgevindu #submitfelt").click(function() { 
//		settRuteTilBestilling(\$("#velgevindu").data('bid'), 0, \$("#editfelt).val(), this.parent().parent());
		settRuteTilBestilling(\$("#velgevindu").data('bid'), 0, \$("#ruteeditfelt").val(), aktivCelle);
		});
		

	\$("#velgevindu").hide();


	\$('FORM.deleteform').submit(function() {
	    var c = confirm("Are you sure you want to delete this triad?");
	    return c;
		});

	\$("#tabell").on("click", "TD.toggle", function() {
// \$("TD.toggle").click(function() {
    var cell = tabell.cell( this );
    var naa = \$(this).html();
    var verdier = \$(this).data('vals').split(',');
    var jqcelle = \$(this);
    var pos = verdier.indexOf(naa);
	var tr = \$(this).closest('TR');
	var kn = tr.data('kn');
	var kv = tr.data('kv');
	var idx = tabell.cell(\$(this)).index().column;	
	var ch  = tabell.column(idx).header();
	var col  = \$(ch).data('col');

	console.log('verdier: ' + verdier + ', type: ' + typeof(verdier));

    if (pos == (verdier.length -1)) { neste = verdier[0]; } else { neste = verdier[pos + 1]; }

	\$.get( ("instaUpdate.cgi?table=" + '$tabell' + "&col=" + col + "&kn=" + kn + "&kv=" + kv + "&verdi=" + encodeURIComponent(neste)), function( data ) {
		// Hvis vi får tilbake det samme vi sendte, gikk det greit
		if (data == neste) {
			jqcelle.removeClass(col + naa).addClass(col + neste);
			cell.data(neste);
			// cell.redraw();
			}
		else { alert('uventet svar fra server: ' + data + ', skulle vært ' + neste) }
		});
	});

	\$("TD.bitToggle").click(function() {
	    var cell = tabell.cell( this );
	    var naa = \$(this).html();
	    var bit = \$(this).data('bit');
	    var col =  \$(this).data('source');
	    var jqcelle = \$(this);
		var tr = \$(this).closest('TR');
		var kn = tr.data('kn');
		var kv = tr.data('kv');
		var idx = tabell.cell(\$(this)).index().column;	
		var ch  = tabell.column(idx).header();

		var neste = "(" + col + "::bit(8) # " + bit + "::bit(8))::int";

		\$.get( ("instaUpdate.cgi?table=" + '$rt' + "&q=0&col=" + col + "&kn=" + kn + "&kv=" + kv + "&verdi=" + encodeURIComponent(neste)), function( data ) {
			// Vi får ikke noen fornuftig respons. Anta at det gikk bra
			var nesteverdi = (( naa == 0) ? 1 : 0);
			console.log( 'naa: ' + naa + ', nesteverdi: ' + nesteverdi );
			jqcelle.removeClass('st' + naa).addClass('st' + nesteverdi);
			cell.data(nesteverdi);
			// cell.redraw();
			console.log('Svar fra server: ' + data);
		});

	});

	\$("TD.choice").click(function(evt) {
		console.log('valgboks');
		 evt.preventDefault();
		 evt.stopPropagation();

	    var cell = tabell.cell( this );
	    var bid = \$(this).data('bid');
	    var naa = \$(this).html();
	    var col =  \$(this).data('source');
	    var jqcelle = \$(this);
		var tr = \$(this).closest('TR');
		var kn = tr.data('kn');
		var kv = tr.data('kv');
		var idx = tabell.cell(\$(this)).index().column;
		var ch  = tabell.column(idx).header();

		var velgeVindu = \$("#velgevindu");
		
		// Fjerner gammel moro
		velgeVindu.find('.verdi').remove();
		aktivCelle = cell;
		
		// Data for velgevinduets tekstfelt
		velgeVindu.data('bid', \$(this).data('bid'));
		
		
		for (var key in kjoreruter) {
			if (kjoreruter[key].length) {
				var valgfelt = \$("<div>").addClass('verdi').html(key + '/' + kjoreruter[key]).data('kid', key).data('bid', bid);
			//	valgfelt.click(function() { alert('valgfelt ' + \$(this).html() + '/' + \$(this).data('kid') + '/' + \$(this).data('bid')) });
				valgfelt.click(function() { settRuteTilBestilling(\$(this).data('bid'), \$(this).data('kid'), '', cell) });
				velgeVindu.append(valgfelt);
				}
			}
		\$("#velgevindu").css("left", (event.clientX - 70));
		\$("#velgevindu").css("top", (evt.pageY - 170));
		
		velgeVindu.show();
		
		});

	\$("#tabell").on("click", "TD.red", function(evt) {
//	\$("TD.red").click(function(evt) {
		 evt.preventDefault();
		 evt.stopPropagation();
	     var cell = tabell.cell( this );
	     var t = this;
	     edited = cell;
	
	
		var tr = \$(this).closest('TR');
		var kn = tr.data('kn');
		var kv = tr.data('kv');
		var val = \$(this).html();
	//	var idx = \$(this).index().column;
		var idx = tabell.cell(this).index().column;	
		
		var ch  = tabell.column(idx).header();
	//	var cn  = \$(ch).data('col');
		var cn  = \$(this).data('col') || \$(ch).data('col');

		// manually handle these
		if (cn == "words1") { cn = "words[1]"; }
		if (cn == "words2") { cn = "words[2]"; }
		if (cn == "words3") { cn = "words[3]"; }
		
	//	alert(kn + '/' + kv);
		
		// Tabell kan være kodet som et datafelt eller default.
		
		\$("#editfelt").data('uid', kn);	
		\$("#editfelt").data('row', kv);	
	

		var offset = \$(evt).offset;
		\$("#editwindow").css("left", (event.clientX - 80));
		\$("#editwindow").css("top", (evt.pageY - 60));
		\$("#editfelt").data('table', (\$(this).data('table') || '$tabell'));	
		\$("#editfelt").data('col', (\$(this).data('id') || cn));	
		\$("#editfelt").data('kv', kv);	
		\$("#editfelt").data('kn', kn);	
		
		\$("#editfelt").val(val);	
		\$("#editwindow").fadeIn();
		\$("#editfelt").focus();
		\$("#editfelt").val(val);	
		setTimeout(function () { \$("#editfelt").select(); }, 50);
		})

	\$("#lukkefelt").click(function() {  \$("#editwindow").hide(); \$("#submitfelt").removeClass('aktivert'); })

	\$("#submitfelt").click(function() { 
		var table   = 	\$("#editfelt").data('table');	
		var col     = 	\$("#editfelt").data('col');	
		var kn      = 	\$("#editfelt").data('kn');	
		var kv      = 	\$("#editfelt").data('kv');
		var verdi = 	\$("#editfelt").val();
	
		\$.get( ("instaUpdate.cgi?table=" + table + "&col=" + col + "&kn=" + kn + "&kv=" + kv + "&verdi=" + encodeURIComponent(verdi)), function( data ) {
			// Hvis vi får tilbake det samme vi sendte, gikk det greit
			if (data == verdi) {
				edited.data(verdi);
				\$("#editwindow").hide(); 
				\$("#submitfelt").removeClass('aktivert');
				edited.redraw();
				}
			else { alert(verdi + '/' + data) }
			});
		})

		
});

function settRuteTilBestilling (bestilling, rute, navn, celle) {
		\$.get( ("ruteUpdate.cgi?b=" + bestilling + '&r=' + rute + '&navn=' + encodeURIComponent(navn)), function( data ) {
			// alert(bestilling + '/' + rute + '/' + navn + '/' + celle);
			// alert(JSON.stringify(data));
			var respons = data;
			celle.data(respons.navn);
			rad = celle.index().row;
			tabell.cell(rad,0).data(respons.rute);

			kjoreruter[respons.rute] = respons.navn;				
			\$("#velgevindu").hide();
		});
	}	



</script>
</head>
<div id="topp"><a href="/"><div id="logo"></div></a></div></div>
<body>
<div id="editwindow"><div id="lukkefelt">x</div><textarea id="editfelt" onkeyup="auto_grow(this)" onfocus="auto_grow(this)"></textarea><div id="submitfelt">➔</div></div>
<div id="velgevindu"><div id="lukkefelt">x</div><textarea id="ruteeditfelt" onkeyup="auto_grow(this)" onfocus="auto_grow(this)"></textarea><div id="submitfelt">➔</div></div>
<\!--Felter: $felter -->

<h1>Triads</h1>
<div id="meny">$meny</div>


<div style="width:80%;margin-left:10%;">
!;

# New words
if ($error) {
	print qq!<p style="color:red;font-weight:bold">$error</p>!;
	}

print qq!<form method="post" action"backoffice.cgi">
<input type="hidden" name="tid" value="$tid">
<input type="text" class="wordinput" name="word1" placeholder="word 1" value="$w1">
<input type="text" class="wordinput" name="word2" placeholder="word 2" value="$w2">
<input type="text" class="wordinput" name="word3" placeholder="word 3" value="$w3">
<input type="text" class="wordinput" name="common" placeholder="common term" value="$common">
<input type="submit" value="Submit">
<input type="hidden" name="tabell" value="addRow">
</form>!;


print qq!<form>
<p>$table</p>
<table id="tabell" class="cell-border" style="width:100%"><thead><tr>!;

#warn ("Skriver header for $tabell " . join(' ... ', @{$tabeller->{$tabell}}));

for($i=0; $i < scalar @kolonner; $i++) {
	print (qq!<td data-col="! . $tabeller->{$tabell}[$i]->{col} . qq!">$kolonner[$i]</td>!);
	# Mapper kolonnenes navn til orden
#	$orden{$tabeller->{$tabell}[$i]->{col}} = $i;
	
	}
print qq!</tr></thead>!;

if ($tabell eq "triads") {
	$sth = $dbh->prepare(qq!select tid, difficulty, words[1], words[2], words[3], common, solved, used, by, tid, tid from triads order by tid!);
	$sth->execute();
	}

elsif ($tabell eq "users") {
	$sth = $dbh->prepare(qq!select uid, username, registered, lastlogin from users order by uid!);
	$sth->execute();
	}

elsif ($tabell eq "plays") {
	$sth = $dbh->prepare(qq!select p.pid, u.username, p.date, p.score from plays p, users u where p.usr = u.uid order by p.pid desc!);
	$sth->execute();
	}




while (@rader = $sth->fetchrow_array()) {
#	print ("<tr><td>" . join('</td><td>', @rader) . "</td></tr>\n");
	print qq!<tr data-kn="$settings->{$tabell}{keyname}" data-kv="$rader[$settings->{$tabell}{keycol}]">!;

	for($i=0; $i < scalar @rader; $i++) {

		# Annen kilde for instaUpdate?
		local $source = $tabeller->{$tabell}[$i]->{source}->{tabell} || $tabeller->{$tabell}[$i]->{tabell} || $tabell;
		local $val    = $tabeller->{$tabell}[$i]->{val};
		local $col    = $tabeller->{$tabell}[$i]->{source}->{col} || $tabeller->{$tabell}[$i]->{column} || $tabeller->{$tabell}[$i]->{col};
		local $kn     = $tabeller->{$tabell}[$i]->{kn} || undef;
		local $kv     = $tabeller->{$tabell}[$i]->{kv} || undef;

		my $datavals  = "";
		if ($source =~ m/\w/) {
			$datavals .= qq! data-source="$source"!;
			}
		if ($val =~ m/\w/) {
			$datavals .= qq! data-val="$val"!;
			}
		if ($col =~ m/\w/) {
			$datavals .= qq! data-col="$col"!;
			}
		if ($kn =~ m/\w/) {
			$datavals .= qq! data-kn="$kn"!;
			}
		if ($kv =~ m/\w/) {
			$datavals .= qq! data-kv="$kv"!;
			}
		while ($datavals =~ s/\[(.*?)\]/$rader[$settings->{$tabell}{$1}]/) { }
	

		if ($tabeller->{$tabell}[$i]->{type} eq "image") { print (qq!<td class="img">! . (($rader[$i] =~ m/\.(jpg|png)$/) ? qq!<img src="$tabeller->{$tabell}[$i]->{imagepath}/$rader[$i]" class="pw">! : "<img class='pw' src=''>") . qq!<input class="bildeboks handler" type="file" data-target="$tabell\-$rader[1]"></td>!); }
#		elsif ($tabeller->{$tabell}[$i]->{redigerbar}) { print qq!<td class="red" data-table="$tabeller->{$tabell}[$i]->{table}" data-id="$tabeller->{$tabell}[$i]->{id}">$rader[$i]</td>!; }
		elsif ($tabeller->{$tabell}[$i]->{redigerbar}) { print qq!<td class="red" $datavals>$rader[$i]</td></td>!; }
		elsif ($tabeller->{$tabell}[$i]->{type} eq "toggle") { print (qq!<td class="toggle ! . $tabeller->{$tabell}[$i]->{col} . $rader[$i] . qq!" data-vals="! . join(',',@{$tabeller->{$tabell}[$i]->{vals}}) . qq!">$rader[$i]</td>!); }
		elsif ($tabeller->{$tabell}[$i]->{type} eq "bit") { print (qq!<td class="bitToggle st! . $rader[$i] . qq!" data-bit="! . $tabeller->{$tabell}[$i]->{val} . qq!" data-source="! . $tabeller->{$tabell}[$i]->{source} . qq!">$rader[$i]</td>!); }
		elsif ($tabeller->{$tabell}[$i]->{type} eq "choice") { print (qq!<td class="choice" data-source="$i" data-createnew="$tabeller->{$tabell}[$i]->{createnew}"! . $tabeller->{$tabell}[$i]->{val} .  qq!>$rader[$i]</td>!); }
		# Gi opp GP system her, vi trenger kid og bid i cellen
		elsif ($tabeller->{$tabell}[$i]->{type} eq "kjoreplan") { print (qq!<td class="choice" data-bid="$rader[1]" data-source="$i" data-createnew="$tabeller->{$tabell}[$i]->{createnew}"! . $tabeller->{$tabell}[$i]->{val} .  qq!>$rader[$i]</td>!); }
		elsif ($tabeller->{$tabell}[$i]->{type} eq "link") { my $href = $tabeller->{$tabell}[$i]->{href}; while($href =~ s/\[(\w+)\]/$rader[$settings->{$tabell}{$1}]/e) {}; print (qq!<td class="link"><a href="$href">! . $rader[$i] .  qq!</a></td>!); }
#		elsif ($tabeller->{$tabell}[$i]->{type} eq "delete") { my $href = $tabeller->{$tabell}[$i]->{href}; while($href =~ s/\[(\w+)\]/$rader[$settings->{$tabell}{$1}]/e) {}; print (qq!<td class="link"><a href="javascript:if(confirm('Are you sure?')) { document.location.href = document.location.href + '$href'}">delete</a></td>!); }
		elsif ($tabeller->{$tabell}[$i]->{type} eq "edit") { my $href = $tabeller->{$tabell}[$i]->{href}; while($href =~ s/\[(\w+)\]/$rader[$settings->{$tabell}{$1}]/e) {}; print (qq!<td><form action="backoffice.cgi" method="post" class="edit"><input type="hidden" name="tid" value="$rader[$i]"><input type="hidden" name="tabell" value="edit"><input type="submit" value="Edit"></form></td>!); }
		elsif ($tabeller->{$tabell}[$i]->{type} eq "delete") { my $href = $tabeller->{$tabell}[$i]->{href}; while($href =~ s/\[(\w+)\]/$rader[$settings->{$tabell}{$1}]/e) {}; print (qq!<td><form action="backoffice.cgi" method="post" class="deleteform"><input type="hidden" name="tid" value="$rader[$i]"><input type="hidden" name="tabell" value="delete"><input type="submit" value="Delete"></form></td>!); }
		else { print qq!<td>$rader[$i]</td>!; }
		
		# Skal noe summeres
		if ($tabeller->{$tabell}[$i]->{summer}) { $sum[$i] += $rader[$i]; }
		
#		print (qq!<td! . (($tabeller->{$tabell}[$i]->{redigerbar}) ? qq! class="red"! : "") . (($tabeller->{$tabell}[$i]->{type} eq "toggle") ? (qq! class="toggle" data-vals="! . join(',',@{$tabeller->{$tabell}[$i]->{vals}}) . qq!"!) : ""). qq!>$rader[$i]</td>!);
		}

	print "</tr>\n";
	}

if (scalar @summer) {
	# Benytter siste rad for å vite hvor mange kolonner vi har
	print qq!<tfoot><tr>!;
	for($i=0; $i < scalar @kolonner; $i++) {
		if ($sum[$i]) {
			print qq!<td><b>$sum[$i]</td>!;
			}
		else {
			print qq!<td></td>!;
			}
		}
	print qq!</tr></tfoot>!;
	}



print qq!</table></form>
!;


print qq!<hr>!;
#print Dumper @summer;
#print "/";
#print scalar @summer;
print qq!</div>
</body>
</html>
!;

