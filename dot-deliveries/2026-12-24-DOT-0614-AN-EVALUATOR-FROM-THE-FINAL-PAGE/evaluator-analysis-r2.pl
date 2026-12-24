#!/usr/bin/env perl
use v5.36;
use utf8;
use Math::BigInt try => 'Calc';
use JSON::PP;
use Encode qw(decode FB_CROAK);
my $j=JSON::PP->new->utf8->canonical->allow_bignum;
sub refuse($msg){ print STDERR "document: $msg\n"; exit 2 }
sub lim($msg){ print STDERR "incomplete: $msg\n"; exit 3 }
sub nat($x){ return defined($x) && !ref($x) && "$x" =~ /\A(?:0|[1-9][0-9]*)\z/ || ref($x) eq 'Math::BigInt' }
sub big($x){ Math::BigInt->new("$x") }
sub bits($x){ length(big($x)->as_bin)-2 }
sub max($x,$y){$x>$y?$x:$y}
sub min($x,$y){$x<$y?$x:$y}
sub ar($x){ref($x) eq 'ARRAY'}
sub obj($x){ref($x) eq 'HASH'}
sub need($x,$m){unless($x){lim($m) if $m =~ /ground unsupported/;refuse($m)}}
my ($path,$obs)=@ARGV; need(defined($obs)&&($obs eq 'ordinary'||$obs eq 'linked-exact'),'observer');
open my $fh,'<:raw',$path or refuse('input'); local $/; my $raw=<$fh>; close $fh;
need(length($raw)<=8_000_000,'length');
need($raw !~ /\\/,'escape');
# Independent tokenizer to reject forbidden primitives, repeated keys and deep trees.
my $s=eval{decode('UTF-8',my $copy=$raw,FB_CROAK)}; need(defined $s,'UTF8');
my $p=0; sub ws(){ $p++ while $p<length($s)&&substr($s,$p,1)=~/[ \t\n\r]/ }
sub tokenstr(){ws(); substr($s,$p) =~ /\A"([^"\x00-\x1f]*)"/ or refuse('string'); my $z=$1;$p+=length($z)+2;return $z}
sub scan($depth){ws();my $t=substr($s,$p,1);if($t eq '{'||$t eq '['){need($depth<64,'depth');$p++;ws();my $end=$t eq '{'?'}':']';if(substr($s,$p,1) eq $end){$p++;return} my %seen;while(1){if($t eq '{'){my $k=tokenstr();need(!$seen{$k}++,'repeated key');ws();need(substr($s,$p++,1) eq ':','colon')}scan($depth+1);ws();my $sep=substr($s,$p++,1);last if $sep eq $end;need($sep eq ',','separator')}return}
if($t eq '"'){tokenstr();return} if(substr($s,$p)=~/\A(?:0|[1-9][0-9]*|null)/){$p+=length($&);return}refuse('token')}
scan(0);ws();need($p==length($s),'trailing');my $d=eval{$j->decode($raw)};need(obj($d),'document object');
sub keysis($o,@ks){need(obj($o),'object');need(join(',',sort keys %$o) eq join(',',sort @ks),'members')}
keysis($d,qw(batch start context pool admissions offered builtin_pool grant declarations program selection));
keysis($d->{context},qw(admission admission_map build descriptors export program schedule scope));
keysis($d->{context}{descriptors},qw(canonical hash profile));
my $ctx=$d->{context}; need($ctx->{descriptors}{profile} eq 'a4-pair'&&$ctx->{descriptors}{canonical} eq 'K0'&&$ctx->{descriptors}{hash} eq 'H0'&&$ctx->{export} eq 'b'&&$ctx->{scope} eq 'serial-root','context');
my %choices=(option=>2,order=>3,truth=>2);my $decl=$d->{declarations}; my @decl=obj($decl)?map {[$_,$decl->{$_}]} keys %$decl : @$decl;
for(@decl){need(ar($_)&&@$_==2&&nat($_->[1]),'declaration');need(!exists $choices{$_->[0]},'duplicate choice (ground unsupported)');need($_->[0]!~/[.(),⟨⟩]/,'choice name');$choices{$_->[0]}=$_->[1]}
my $pool=$d->{pool};need(obj($pool),'pool');
my %cache;my %busy;my %contents;my $formed=0;
sub N($x,$r){ {k=>'natural',n=>big($x),r=>$r} }
sub T($a,$r){ {k=>'tuple',a=>$a,r=>$r} }
sub K($name,$count,$alt,$v,$r){ {k=>'case',name=>$name,count=>$count,alt=>$alt,a=>[$v],r=>$r} }
sub textval($v,$depth=0){lim('result depth') if $depth>100;return "$v->{n}" if $v->{k} eq 'natural'; if($v->{k} eq 'tuple'){my $result='⟨'.join(',',map{textval($_,$depth+1)} @{$v->{a}}).'⟩';lim('result text') if length($result)>1_000_000;return $result} return "$v->{name}.$v->{alt}(".textval($v->{a}[0],$depth+1).")"}
my $zero=N(0,['canonical','natural-zero']);my $seedzero=0;
sub poolv($label){need(exists $pool->{$label},'pool ref');return $cache{$label} if exists $cache{$label};need(!$busy{$label}++,'pool cycle');my $v=$pool->{$label};my $out;
if(nat($v)){$out=N($v,$label)}
elsif(ar($v)&&$v->[0] eq 'natural'){need(@$v==3&&nat($v->[1])&&$v->[1]>0&&length($v->[2])==$v->[1]&&$v->[2]=~/\A(?:0|[01]*1)\z/,'binary literal');$out=N(Math::BigInt->from_bin('0b'.reverse($v->[2])),$label)}
elsif(ar($v)&&$v->[0] eq 'tuple'){need(@$v==2&&ar($v->[1]),'tuple');$out=T([map{poolv($_)}@{$v->[1]}],$label)}
elsif(ar($v)&&$v->[0] eq 'case'){need(@$v==5&&nat($v->[2])&&nat($v->[3])&&$v->[3]<$v->[2],'stored tag');$out=K($v->[1],$v->[2],$v->[3],poolv($v->[4]),$label)}
else{refuse('value')}
if($out->{k} eq 'natural'&&$out->{n}==0){$out=$zero;$seedzero=1}
my $key=textval($out);need(!$contents{$key}++,'duplicate content');delete $busy{$label};return $cache{$label}=$out}
poolv($_) for keys %$pool;
need(ar($d->{offered})&&@{$d->{offered}}==1,'offered'); my $handle=$d->{offered}[0];need(exists $d->{admissions}{$handle},'missing offered (ground unsupported)');
my $input=poolv($d->{admissions}{$handle});my $prog=$d->{program};keysis($prog,qw(entry definitions));my $entry=$prog->{entry};my $defs=$prog->{definitions};
my $empty=T([],['builtin','empty-tuple']);my $none;my %rooted;
sub rootv($v){return if $rooted{$j->encode($v->{r})}++;if($v->{k} eq 'tuple'&&!@{$v->{a}}){$empty=$v}if($v->{k} eq 'case'){need(exists $choices{$v->{name}} && $choices{$v->{name}}==$v->{count},'root choice (ground unsupported)');if($v->{name} eq 'option'&&$v->{alt}==0&&$v->{a}[0]{k} eq 'tuple'&&!@{$v->{a}[0]{a}}){$none=$v}}rootv($_) for @{$v->{a}//[]}}
rootv($input);rootv(poolv($_)) for @{$d->{builtin_pool}};
my %allowed=map {$_=>1} qw(add sub compare mul divmod shl shr and or xor);
for my $def(keys %$defs){my $de=$defs->{$def};need(obj($de->{sites})&&ar($de->{parameters}),'definition');for my $o(keys %{$de->{sites}}){my $n=$de->{sites}{$o};need(ar($n)&&scalar(@$n),'node');rootv(poolv($n->[1])) if $n->[0] eq 'literal';need($allowed{$n->[1]},'operation') if $n->[0] eq 'prim'}}
$none//=K('option',2,0,$empty,['builtin','none']);
need(exists $defs->{$entry}&&exists $defs->{$entry}{root}&&@{$defs->{$entry}{parameters}}==1,'entry');
need(nat($d->{grant}{W})&&nat($d->{grant}{C}),'grant (ground unsupported)');
sub valid_sel($sel,$strict=1){need(ar($sel)&&@$sel==3&&nat($sel->[2]),'selection syntax');return unless $strict;
my($def,$site,$v)=@$sel;my $known=exists $defs->{$def}&&($site eq 'entry'&&$def eq $entry||exists $defs->{$def}{sites}{$site}&&$defs->{$def}{sites}{$site}[0] ne 'let'&&$defs->{$def}{sites}{$site}[0] ne 'case_of');
need($known&&$v>0,'selection (ground unsupported)')}
valid_sel($d->{selection},$obs eq 'linked-exact');
my $schedule=$ctx->{schedule};
if(obj($schedule)){keysis($schedule,qw(selection after cause));my $sel=$schedule->{selection};need(ar($sel)&&@$sel==3&&nat($sel->[2])&&$sel->[2]>0,'schedule selection');my($def,$site)=@$sel;need(exists $defs->{$def}&&($site eq 'entry'&&$def eq $entry||exists $defs->{$def}{sites}{$site}&&$defs->{$def}{sites}{$site}[0] ne 'let'&&$defs->{$def}{sites}{$site}[0] ne 'case_of'),'schedule selection');need($schedule->{after}=~/\A(?:before-quote|hold|commit)\z/,'schedule phase')}
else{need($schedule eq 'no-external-interruption','schedule')}
my %reach;my @todo=($entry);
while(@todo){my $def=shift @todo;next if $reach{$def}++;my $f=$defs->{$def};my @sites;
if(exists $f->{root}){@sites=keys %{$f->{sites}}}else{my @roots;for my $r(@{$f->{rules}}){push @roots,$r->{body};last unless grep{$_->[0] ne 'var'}@{$r->{patterns}}}
my %seen;while(@roots){my $o=shift @roots;next if $seen{$o}++;push @sites,$o;my($t,@v)=@{$f->{sites}{$o}};push @roots,$t eq 'let'||$t eq 'get'?@v:$t eq 'call'||$t eq 'prim'?@{$v[1]}:$t eq 'tuple'?@{$v[0]}:$t eq 'case'?($v[2]):$t eq 'length'?($v[0]):$t eq 'case_of'?($v[0],map({$_->[1]}@{$v[2]}),defined($v[3])?$v[3]:()):()}}
for my $o(@sites){my($t,@v)=@{$f->{sites}{$o}};push @todo,$v[0] if $t eq 'call';my @args=$t eq 'prim'?@{$v[1]}:$t eq 'get'?@v:$t eq 'length'?($v[0]):();for my $arg(@args){my $an=$f->{sites}{$arg};while($an->[0] eq 'let'){$an=$f->{sites}{$an->[2]}}need($an->[0] ne 'case_of','B14 analysis screen')}}
}
my ($W,$C)=map{big($_)}@{$d->{grant}}{qw(W C)};my ($IW,$IC)=($W->copy,$C->copy);
my %visit;my $ordinal=0;my $evcount=0;my $activation=0;my @events;my $sample;
my $stop;my $failure;my @failure_values;
sub h($v){$v->{k} eq 'natural'?bits($v->{n}):1}
sub rr(){['formed',++$formed]}
sub selected($sel,$def,$occ,$v){ar($sel)&&@$sel==3&&$sel->[0] eq $def&&$sel->[1] eq $occ&&$sel->[2]==$v}
sub event($def,$occ,$a,$event,$price,$make){
 lim('events') if ++$evcount>100_000; my $v=++$visit{"$def.$occ"};my $sched=$ctx->{schedule};my $after=obj($sched)&&selected($sched->{selection},$def,$occ,$v)?$sched->{after}:'';
 my $record={definition=>$def,occurrence=>$occ,visit=>$v,activation=>$a,event=>$event,balances_before=>[$W->copy,$C->copy]};
 push @events,$record;
 if($after eq 'before-quote'){$stop={cause=>$sched->{cause}};$record->{phase}='HostStop';die "STOP\n"}
 my ($w,$c,$compute)=$price->();$record->{requested}=[$w,$c];
 if(!defined($w)||$W<$w){$stop={axis=>'work'};$record->{phase}=defined($c)&&$c>0?'PairCheck':'WorkCheck';die "STOP\n"}
 if(defined $compute){($c,$make)=$compute->();$record->{requested}=[$w,$c]}
 if($C<$c){$stop={axis=>'construction'};$record->{phase}=defined($compute)?'ConstructionCheck':'PairCheck';die "STOP\n"}
 if($after eq 'hold'){$stop={cause=>$sched->{cause}};$record->{phase}='HostStop';die "STOP\n"}
 $W=$W-$w;$C=$C-$c;$ordinal++;$record->{phase}='Commit';$record->{debit}=[$w,$c];$record->{settled}=[$W,$C];
 my $value=$make->(); $record->{reference}=$value->{r} unless $event eq 'call';
 if(selected($d->{selection},$def,$occ,$v)){$sample=[[$w,$c],[$W,$C]]}
 if($after eq 'commit'){$stop={cause=>$sched->{cause}};die "STOP\n"}
 return $value;
}
sub pay($def,$occ,$act,$kind,$w,$c,$make){event($def,$occ,$act,$kind,sub{($w,$c,undef)},$make)}
sub primitive($def,$occ,$act,$op,$X,$Y){
 my $a=h($X);my $b=h($Y);my $m=max($a,$b);my $p=bits(2*($a+$b+2));
 if($X->{k} ne 'natural'||$Y->{k} ne 'natural'){return pay($def,$occ,$act,$op,$a+$b+1,0,sub{$none})}
 my($x,$y)=($X->{n},$Y->{n});
 if($op eq 'compare'){return pay($def,$occ,$act,$op,$a+$b+3+4*$p+1+($a==$b?2*$m:0),2,sub{K('order',3,($x<=>$y)+1,$empty,rr())})}
 my($R,$T,$g);
 if($op eq 'add'){($R,$T,$g)=($m+1,4*$p,2*($m+1))}
 elsif($op eq 'sub'){($R,$T,$g)=($a,4*$p,2*($m+1))}
 elsif($op eq 'mul'){($R,$T,$g)=($a+$b,$a+$b+8*$p,$a*$b+2*($a+$b))}
 elsif($op eq 'divmod'){
 if($y==0){return pay($def,$occ,$act,$op,$a+$b+4,3,sub{T([$zero,$X],rr())})}
 if($a<$b){return pay($def,$occ,$act,$op,$a+$b+2*($a+4)+8*$p,$a+4,sub{my $q=N(0,rr());my $r=N($x,rr());T([$q,$r],rr())})}
 my $B=$b+1;my $K=max(1,$a-$b+1);($R,$T,$g)=($a+4,$B+$K+8*$p,$B+$K*($B+1)+$b+$a+4)}
 elsif($op eq 'shl'){
 if($x==0){return pay($def,$occ,$act,$op,$a+$b+1+4*bits(6)+1,1,sub{N(0,rr())})}
 # Certified stop depends on W at the reached quote, handled inside closure below.
 }
 elsif($op eq 'shr'){if($b>bits($a)){($R,$T,$g)=(1,4*bits(2*($a+2)),1)}
 else{my $l=$b==1?0:2**($b-1);$R=max(1,$a-$l);($T,$g)=(4*bits(2*($a+2)),$b+$R)}}
 elsif($op eq 'and'||$op eq 'or'||$op eq 'xor'){$R=$op eq 'and'?min($a,$b):$m;($T,$g)=(4*$p,$R+1)}
 else{refuse('unknown primitive')}
 return event($def,$occ,$act,$op,sub{
 if($op eq 'shl'){return(undef,undef,undef) if $b>=bits($W)+2;lim('shift width cap') if $b>20; $R=$a+2**$b-1;($T,$g)=(4*bits(2*($R+2)),$b+$R)}
 my $w=$a+$b+$R+$T+$g;
 return($w,undef,sub{
 if($op eq 'divmod'){my $q=$x->copy->bdiv($y);my $r=$x->copy->bmod($y);return(3+bits($q)+bits($r),sub{my $qv=N($q,rr());my $rv=N($r,rr());T([$qv,$rv],rr())})}
 my $n;
 if($op eq 'add'){$n=$x+$y}
 elsif($op eq 'sub'){$n=max(0,$x-$y)}
 elsif($op eq 'mul'){$n=$x*$y}
 elsif($op eq 'shl'){lim('result width') if $y>1_000_000;$n=$x->copy->blsft($y)}
 elsif($op eq 'shr'){$n=$y>=$a?big(0):$x->copy->brsft($y)}
 elsif($op eq 'and'){$n=$x->copy->band($y)}
 elsif($op eq 'or'){$n=$x->copy->bior($y)}
 elsif($op eq 'xor'){$n=$x->copy->bxor($y)}
 return(bits($n),sub{N($n,rr())})
 })},sub{die "internal"});
}
sub matchpat($pat,$val,$bindings,$prefix){if($pat->[0] eq 'var'){$bindings->{"$prefix.$pat->[1]"}=$val;return 1}
return 0 if $val->{k} ne 'case'||$val->{name} ne $pat->[1]||$val->{alt}!=$pat->[2];
return $val->{a}[0]{k} eq 'tuple'&&!@{$val->{a}[0]{a}} unless @{$pat->[3]};
return matchpat($pat->[3][0],$val->{a}[0],$bindings,$prefix)}
our $depth=0;
sub evalsite($def,$occ,$act,$env){local $depth=$depth+1;lim('depth') if $depth>500;
 my $node=$defs->{$def}{sites}{$occ};need(ar($node),'site');my($t,@v)=@$node;
 if($t eq 'local'){need(exists $env->{$v[0]},'local');return pay($def,$occ,$act,$t,1,0,sub{$env->{$v[0]}})}
 if($t eq 'literal'){my $x=poolv($v[0]);return pay($def,$occ,$act,$t,1,0,sub{$x})}
 if($t eq 'let'){my $x=evalsite($def,$v[0],$act,$env);return evalsite($def,$v[1],$act,{%$env,"$def.$occ"=>$x})}
 if($t eq 'case_of'){my $x=evalsite($def,$v[0],$act,$env);return $none unless $x->{k} eq 'case'&&$x->{name} eq $v[1];if($x->{k} eq 'case'&&$x->{name} eq $v[1]){for(my $i=0;$i<@{$v[2]};$i++){my($alt,$body)=@{$v[2][$i]};return evalsite($def,$body,$act,{%$env,"$def.$occ.b$i"=>$x->{a}[0]}) if $x->{alt}==$alt}}
 return defined($v[3])?evalsite($def,$v[3],$act,$env):$none}
 if($t eq 'call'){my($target,$args)=@v;my @args=map{evalsite($def,$_,$act,$env)}@$args;my $f=$defs->{$target};need(defined $f&&@args==@{$f->{parameters}}&&@args>0,'call arity');
 pay($def,$occ,$act,$t,1,0,sub{$args[0]});my $new=++$activation;
 if(exists $f->{root}){my %new;@new{map{"$target.$_"}@{$f->{parameters}}}=@args;return evalsite($target,$f->{root},$new,\%new)}
 for(my $i=0;$i<@{$f->{rules}};$i++){my $r=$f->{rules}[$i];my %b;my $ok=1;for(my $j=0;$j<@args;$j++){$ok=0,last unless matchpat($r->{patterns}[$j],$args[$j],\%b,"$target.r$i")}return evalsite($target,$r->{body},$new,\%b) if $ok}
 @failure_values=@args;$failure={held=>[],payload=>{definition=>$target,arguments=>[map{render($_)}@args]}};die "FAIL\n"}
 if($t eq 'tuple'){my @xs=map{evalsite($def,$_,$act,$env)}@{$v[0]};my $c=1+@xs;my $w=$c;$w+=h($_) for @xs;return pay($def,$occ,$act,$t,$w,$c,sub{T(\@xs,rr())})}
 if($t eq 'case'){my($name,$alt,$payload)=@v;my $x=evalsite($def,$payload,$act,$env);need(exists $choices{$name}&&$alt<$choices{$name},'case tag');return pay($def,$occ,$act,$t,h($x)+2,2,sub{K($name,$choices{$name},$alt,$x,rr())})}
 if($t eq 'length'){my $x=evalsite($def,$v[0],$act,$env);return pay($def,$occ,$act,$t,h($x)+1,0,sub{$none}) unless $x->{k} eq 'tuple';my $n=scalar @{$x->{a}};my $nwidth=bits($n);return pay($def,$occ,$act,$t,1+$nwidth,$nwidth,sub{N($n,rr())})}
 if($t eq 'get'){my $x=evalsite($def,$v[0],$act,$env);my $i=evalsite($def,$v[1],$act,$env);return pay($def,$occ,$act,$t,h($x)+h($i)+1,0,sub{$x->{k} eq 'tuple'&&$i->{k} eq 'natural'&&$i->{n}<@{$x->{a}}?$x->{a}[$i->{n}]:$none})}
 if($t eq 'prim'){my($op,$args)=@v;my @xs=map{evalsite($def,$_,$act,$env)}@$args;return primitive($def,$occ,$act,$op,@xs)}
 refuse('unsupported node')}
sub render($v){$v->{k} eq 'natural'?$v->{n}:textval($v)}
my $result;
eval {pay($entry,'entry',undef,'entry',1,0,sub{$input});$activation=1;$result=evalsite($entry,$defs->{$entry}{root},1,{"$entry.$defs->{$entry}{parameters}[0]"=>$input})};
die $@ if $@&&$@ ne "STOP\n"&&$@ ne "FAIL\n";
my $projection={public_actions=>[],later_readable_state=>{}};
if($stop){$projection->{stop}=$stop}elsif($failure){$projection->{failure}=$failure}else{$projection->{result}=render($result)}
if($obs eq 'linked-exact'){($projection->{selected_debit},$projection->{available})=@{$sample//[[0,0],[$W,$C]]}}
my @accesses;
sub accessv($v,$fail=undef){lim('projection accesses') if @accesses>100000;my %base=(phase=>'Projection',observer=>$obs,reference=>$v->{r});$base{failure_argument}=$fail if defined $fail;
push @accesses,{%base,access=>$v->{k} eq 'natural'?'natural-payload':'construction-header'};return if $v->{k} eq 'natural';for(my $i=0;$i<@{$v->{a}};$i++){my $ch=$v->{a}[$i];push @accesses,{%base,access=>'construction-slot',position=>$i+1,obtained_reference=>$ch->{r}};accessv($ch,$fail)}}
if($result){accessv($result)}elsif($failure){for(my $i=0;$i<@failure_values;$i++){accessv($failure_values[$i],$i+1)}}
my $public={batch=>$d->{batch},start=>$d->{start},observer=>$obs,kind=>'public-projection',projection=>$projection,private_projection_accesses=>\@accesses};
print $j->encode({public_projection=>$public,projection=>$projection,paid=>[$IW-$W,$IC-$C],available=>[$W,$C],events=>\@events,kind=>'reduced-semantic-record-not-full-wire'}),"\n";
