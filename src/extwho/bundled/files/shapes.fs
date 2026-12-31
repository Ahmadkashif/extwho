module Shapes

type Shape =
    | Circle of float
    | Square of float

let area shape =
    match shape with
    | Circle r -> System.Math.PI * r * r
    | Square a -> a * a

printfn "%f" (area (Circle 2.0))
