: star ( -- ) 42 emit ;
: stars ( n -- ) 0 ?do star loop ;
: triangle ( n -- ) 1+ 1 ?do i stars cr loop ;
variable size
5 size !
size @ triangle
