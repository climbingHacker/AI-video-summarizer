{
  description = "AI video analysis tool";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixpkgs-unstable";
  };

  outputs =
    { self, nixpkgs }:
    let
      system = "x86_64-linux";
      pkgs = nixpkgs.legacyPackages.${system};
      pythonEnv = with pkgs; [
        (python314.withPackages (
          ps: with ps; [
            opencv-python
            openai
            pyyaml
          ]
        ))
        ffmpeg
      ];

      ai-vid-pkg = pkgs.writeShellApplication {
        name = "AI-vid";
        runtimeInputs = pythonEnv;
        text = ''
          export PYTHONPATH="./''${PYTHONPATH:+:$PYTHONPATH}"
          exec python3 ${./src/ai_video_summarizer/__init__.py} "$@"
        '';
      };

    in
    {
      devShells.${system} = rec {
        python = pkgs.mkShell {
          packages = pythonEnv ++ [
            pkgs.uv
            pkgs.python314Packages.pipx
          ];
        };
        default = python;
      };

      apps.${system} = rec {
        AI-vid = {
          type = "app";
          program = "${ai-vid-pkg}/bin/AI-vid";
        };
        default = AI-vid;
      };
    };
}
