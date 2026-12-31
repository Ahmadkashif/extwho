#import "Window.h"

@implementation Window

- (void)show:(NSString *)title {
    [self setTitle:title];
    NSLog(@"shown %@", title);
}

@end
