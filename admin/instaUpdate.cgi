#!/usr/bin/perl


use CGI '-utf8';
# use URI::Escape;
use utf8;
use DBD::Pg;

my $KKdb     = "dbi:Pg:dbname=triads";
my $KKdbuser = "triads";
my $KKdbpass = "triads";

my $dbh = &dblogin();
my $par = CGI->new; 

sub dblogin {
    $dbh = DBI->connect($KKdb, $KKdbuser, $KKdbpass) || die "dblogin unsuccessful: $DBI::errstr";
    return $dbh;
}

$table = $par->param('table');
$col   = $par->param('col');
$kn    = $par->param('kn');
$kv    = $par->param('kv');
$verdi = $par->param('verdi');
$quote = (($par->param('q') eq "0") ? 0 : 1); # Standard er quote
$dbh = dblogin();

warn ('qoute: ' . $par->param('q') . '/' . $quote);

if ($quote) {
	$sth = $dbh->prepare(qq!update $table set $col = '$verdi' where $kn = '$kv'!);
	warn qq!update $table set $col = '$verdi' where $kn = '$kv'!;
	}
else {
	$sth = $dbh->prepare(qq!update $table set $col = $verdi where $kn = '$kv'!);
	warn qq!update $table set $col = $verdi where $kn = '$kv'!;
	}	
$rc = $sth->execute();

binmode STDOUT, ":utf8";

print "Content-type: text/html\n\n";


if ($rc) {
	print qq!$verdi!;
	}
else {
	print qq!!;
	}

