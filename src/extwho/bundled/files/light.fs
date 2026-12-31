#version 330 core
in vec3 normal;
out vec4 color;
uniform vec3 lightDir;

void main() {
    float d = max(dot(normalize(normal), lightDir), 0.0);
    color = vec4(vec3(d), 1.0);
}
