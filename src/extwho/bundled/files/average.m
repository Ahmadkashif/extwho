% mean of the positive values
function y = average(x)
  x = x(x > 0);
  y = sum(x) / numel(x);
  fprintf('%d values\n', numel(x));
end
