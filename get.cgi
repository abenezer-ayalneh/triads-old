#!/usr/bin/perl

# BACKOFFICE - TRIADS

#use cPanelUserConfig;  # Not needed in Docker environment
use utf8;
use CGI;
use JSON;
use Data::Dumper;
use DBI;
use HTML::Entities;

#my $KKdb     = "dbi:Pg:dbname=triads";
#my $KKdbuser = "triads";
#my $KKdbpass = "triads";

my $KKdb     = "dbi:Pg:dbname=gametrix_triads;host=triads_db;port=5432";
my $KKdbuser = "gametrix";
my $KKdbpass = "MentoMeter";

sub dblogin {
    $dbh = DBI->connect($KKdb, $KKdbuser, $KKdbpass) || die "dblogin har problemer: $DBI::errstr";
    return $dbh;
}


my $dbh = &dblogin();


my %json = ();
my $jref;
$jref = \%json;
my $par    = new CGI;
my $action = $par->param('a');

# JSON-input
my $j = $par->param('POSTDATA') || $par->param('keywords');
$j = $j || "{}"; # Sørg for at vi ikke kræsjer ved null input.
my $input = JSON->new->utf8(0)->decode($j);


binmode STDOUT, "utf8";

print "Content-type: application/json\n\n";
 
if ($action eq "triads") {
	my $number = $dbh->selectrow_array(qq!select count(*) from triads!);
	my $rnd    =  int(rand($number - 3)); 
	my $un     = $par->param('un');
	
	my $triads = $dbh->selectall_hashref(qq!select tid, words from triads where true order by tid offset $rnd limit 3!, 'tid');	
	my $triads = $dbh->selectall_hashref(qq!(select tid, words from triads where difficulty = '1' order by random() limit 1)
	union (select tid, words from triads where difficulty = '2' order by random() limit 1)
	union (select tid, words from triads where difficulty = '3' order by random() limit 1)
	!, 'tid');	

#	my $triads = $dbh->selectall_hashref(qq!(select tid, words from triads where tid in (157, 179, 183))
#	!, 'tid');	

	my @all   = ();
	my @set   = ();
	my @words = ();
	foreach $triad (keys %{$triads}) {
		push(@set, $triads->{$triad}->{tid});
		# Stats for triads
		$dbh->do(qq!update triads set used = used + 1 where tid = $triads->{$triad}->{tid}!);
		foreach $word (0 ... 2) {
			$triads->{$triad}->{words}[$word] =~ s/\/.*$//;
			push(@all, $triads->{$triad}->{words}[$word]);
			}
		}
	
	# @all are in set-order. Shuffle the words
	while ($w = splice(@all, rand @all, 1)) { push (@words, $w) }

	$sth = $dbh->prepare(qq!insert into plays (usr, score) values ((select uid from users where username = ?), 0)!);
	$sth->execute($un);
	($jref->{play}) = $dbh->selectrow_array(qq!select currval('plays_pid_seq')!); 

	$jref->{words}  = \@words;
	$jref->{sets}    = \@set;
	}

if ($action eq "check") {
	my $tids = $par->param('t');
	my $w1   = $par->param('w1');
	my $w2   = $par->param('w2');
	my $w3   = $par->param('w3');

	$w1 =~ s/\'/\'\'/g;
	$w2 =~ s/\'/\'\'/g;
	$w3 =~ s/\'/\'\'/g;

	decode_entities($w1);
	decode_entities($w2);
	decode_entities($w3);
	
		
	# compare the words without special characters
	
	warn qq!select tid, words from triads where (words[1] ilike '$w1%' or words[1] ilike '$w2%' or words[1] ilike '$w3%') and 
	(words[2] ilike '$w1%' or words[2] ilike '$w2%' or words[2] ilike '$w3%') and
	(words[3] ilike '$w1%' or words[3] ilike '$w2%' or words[3] ilike '$w3%') and
	tid in ($tids)!;

	my $sql = qq!select tid, words from triads where (words[1] ilike '$w1%' or words[1] ilike '$w2%' or words[1] ilike '$w3%') and 
	(words[2] ilike '$w1%' or words[2] ilike '$w2%' or words[2] ilike '$w3%') and
	(words[3] ilike '$w1%' or words[3] ilike '$w2%' or words[3] ilike '$w3%') and
	tid in ($tids)!;

#	my $sql = qq!select tid, words from triads where (words[1] ilike ? or words[1] ilike ? or words[1] ilike ?) and 
#	(words[2] ilike ? or words[2] ilike ? or words[2] ilike ?) and
#	(words[3] ilike ? or words[3] ilike ? or words[3] ilike ?) and
#	tid in ($tids)
#	!;
	
	
#	print "CHECK: $sql\n";
#	my $sth = $dbh->prepare($sql);
#	my $rc  = $sth->execute();
#	my $sth = $dbh->prepare($sql) || die $dbh->errstr;
#	$sth->execute($w1, $w2, $w3, $w1, $w2, $w3, $w1, $w2, $w3) || die $!;
#	$sth->execute() || die $!;

	my ($res) = $dbh->selectrow_hashref($sql);
#	my ($res) = $sth->fetchrow_hashref() || die $!;
#	my ($t, @w) = $sth->fetchrow_array();
	
	warn Dumper $res;
	
	my @words;
	foreach $word (@{$res->{words}}) {
		$word =~ s/.*\///;
		push (@words, $word)
		}
	
	
	$jref->{words} = \@words;
#	$jref->{sql} = $sql;
	$jref->{rc} = $rc;
	# Force string
	$jref->{tid} = ($res->{tid} . "");
	
	# Success? Update solved column to make statistics
	if (int($rc)) {
		$dbh->do(qq!update triads set solved = solved + 1 where tid = $res->{tid}!);
		}
	
	}

if ($action eq "final") {
	my $tid = $par->param('tid');
	$sth = $dbh->prepare(qq!select common from triads where tid = ?!);
	$sth->execute($tid);
	my $common = $sth->fetchrow_array();
	my @letters = split(//, $common);
	my $first   = $letters[0];
	
	$common =~ s/[A-Z]/X/g;
	$jref->{letters} = $common;
	$jref->{first} = $first;

	}


if ($action eq "checkfinal") {
	my $tid = $par->param('tid');
	my $word = $par->param('word');
	my $play = $par->param('play');
	my ($stored, $res) = $dbh->selectrow_array(qq!select common, words from triads where tid = $tid!);
	if (uc($stored) eq uc($word)) {
		$jref->{status} = "Correct";
		#$dbh->do(qq!update plays set score = score + 1 where pid = $play!);

		my @words;
		foreach $word (@{$res}) {
			$word =~ s/.*\///;
			push (@words, $word)
			}
		$jref->{words} = \@words;
		}
	else {
		$jref->{status} = "Wrong";
		#$dbh->do(qq!update plays set score = score - 1 where pid = $play!);
		}
	$jref->{word} = $word;
	$jref->{tid} = $tid;
	$jref->{stored} = $stored;
	}

if ($action eq "hint") {
	my $t = $par->param('t');
	my $play = $par->param('play');
	
	my @tids = split(/,/, $t);
	# Pick a random tid
	my $tid = $tids[rand @tids]; 
	
	# Fi
	$sth = $dbh->prepare(qq!select words[1], words[2], words[3] from triads where tid = ?!);
	$rc = $sth->execute($tid);
	
	# $dbh->do(qq!update plays set score = score - 1 where pid = $play!);
	
	$jref->{tid} = $tid;
	($w1, $w2, $w3) = $sth->fetchrow_array();
	$w1 =~ s/\/.*$//;
	$w2 =~ s/\/.*$//;
	$w3 =~ s/\/.*$//;

	@{$jref->{words}} = ($w1, $w2, $w3);
	}

if ($action eq "createUsername") {
	open FILE, "< adjectives.txt" or die "Could not open $file: $!\n";
	@array=<FILE>;
	close FILE;
	$adjective = $array[rand @array];
	chomp $adjective;
	$adjective =~ s/(\w+)/\u$1/g;

	open FILE, "< nouns.txt" or die "Could not open $file: $!\n";
	@array=<FILE>;
	close FILE;
	$noun = $array[rand @array];
	chomp $noun;
	$noun =~ s/(\w+)/\u$1/g;
	$min = $dbh->selectrow_array(qq!select extract('second' from current_timestamp)!);
	$min = int($min);
	$jref->{username} = "$adjective$noun$min";
	
	$usernameok = 0;
	while (! $usernameok) {
		my $sth = $dbh->prepare(qq!select uid from users where username = ?!);
		$sth->execute($username);
#		my ($exists) = $sth->fetchrow_array(qq!select * from users where username = '$jref->{username}'!);
		my ($exists) = $sth->fetchrow_array();
		if (! $exists) { $usernameok = 1; } else { $min ++; $jref->{username} = "$adjective$noun$min"; }
		}
	}

if ($action eq "setUsername") {
	my $username = $par->param('un');
	
	# Check if set. Shouldn't be, but we might get collisions
	$sth = $dbh->prepare(qq!select uid, username from users where username = ?!);
	$rc = $sth->execute($username);
	
	($exist, $usr) = $sth->fetchrow_array();
#	warn "SQL: select uid from users where username = '$username';";
#	warn "Exists: $exists";
#	$jref->{rc} = $rc;
	if (! $exist) {
		$sth = $dbh->prepare(qq!insert into users (username) values (?)!);
		$sth->execute($username);
		$jref->{username} = $username;
		my $uid = $dbh->selectrow_array(qq!select currval('users_uid_seq')!);
		$jref->{key} = crypt($username, $uid);
		$jref->{exists} = $exists;
		}
	else {
		$jref->{error} = qq!Sorry. That username is taken. Can you think of something else?!;
		}
	}

if ($action eq "setScore") {
	my $username = $par->param('un');
	my $play     = $par->param('play');
	my $score    = $par->param('s');
	
	$sth = $dbh->prepare(qq!update plays set score = ? where pid = ?!);
	$rc = $sth->execute($score, $play);
	
	}

if ($action eq "setScoreFinal") {
	my $username = $par->param('un');
	my $play     = $par->param('play');
	my $score    = $par->param('s');
	my $sets     = $par->param('sets');
	$sets =~ s/\"//g;
	$sth = $dbh->prepare(qq!update plays set score = ? where pid = ?!);
	$sth->execute($score, $play);
	
    my @solutions = ();
	my $sql = qq!select words[1] as word1, words[2] as word2, words[3] as word3, common from triads where tid in ($sets)!;
	$sth = $dbh->prepare($sql);
	$rc = $sth->execute();
	
	while (($w1, $w2, $w3, $c) = $sth->fetchrow_array()) {
	    my %itm;
	    
	    $w1 =~ s/^.*\///;
	    $w2 =~ s/^.*\///;
	    $w3 =~ s/^.*\///;
	    
	    $itm{w1} = $w1;
	    $itm{w2} = $w2;
	    $itm{w3} = $w3;
	    $itm{c} = $c;
	    push(@solutions, \%itm);
        }
    $jref->{solutions} = \@solutions;    
	($jref->{count}, $jref->{avg}) = $dbh->selectrow_array(qq!select count(*), avg(score) from plays where usr = (select uid from users where username = '$username')!);
	
	}



if ($action eq "userInfo") {
	my $username = $par->param('un');
	my $sth = $dbh->prepare(qq!select count(*), avg(score), to_char(min(date), 'Month DD YYYY') from plays where usr = (select uid from users where username = ?)!);
	my $rc = $sth->execute($username);
	
	($jref->{count}, $jref->{avg}, $jref->{first}) = $sth->fetchrow_array();

	# How many plays today?
	$sth = $dbh->prepare(qq!select count(*) from plays where date = current_date and usr = (select uid from users where username = ?)!);
	my $rc = $sth->execute($username);
	($jref->{today}) = $sth->fetchrow_array();
	}

if ($action eq "verify") {
	my $username = $par->param('un');
	my $key      = $par->param('key');
	
	$sth = $dbh->prepare(qq!select uid, username from users where username = ?!);
	$rc = $sth->execute($username);
	($exist, $usr) = $sth->fetchrow_array();

	my $check = crypt($username, $exist);
	
	if ($check eq $key) {
		$jref->{username} = $username;
		$jref->{key} = $key;
		}

	else {
		$jref->{error} = "Sorry. Key doesn't match username.";
		}
	}



print to_json(\%json);
