use strict;
my %seen;
while (my $line = <STDIN>) {
    chomp $line;
    $seen{$_}++ for split /\s+/, $line;
}
print "$_ $seen{$_}\n" foreach sort keys %seen;
