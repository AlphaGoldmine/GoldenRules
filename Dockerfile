# Use base system specify Version
FROM quantconnect/lean:latest
# #Install newest Git
# RUN add-apt-repository ppa:git-core/ppa && apt update && apt install -y git

# RUN git clone \
#   --depth 1 \
#   --filter=blob:none \
#   --no-checkout \
#   https://github.com/QuantConnect/Lean.git /ENGINE

RUN git clone \
  --depth 1  \
  --filter=blob:none  \
  --sparse \
  https://github.com/QuantConnect/Lean.git /ENGINE

# # Clone only Data Folder specify commit
RUN cd /ENGINE && git sparse-checkout set Data

# Copy Algo files
WORKDIR /Lean/Algorithm.Python
COPY . .
# Run Algo from Main Folder
WORKDIR /Lean/Launcher/bin/Debug
# ENTRYPOINT [ "mono", "QuantConnect.Lean.Launcher.exe" ]
ENTRYPOINT [ "dotnet", "QuantConnect.Lean.Launcher.dll" ]
